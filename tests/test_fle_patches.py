"""Regression tests for fle_patches.py against a real Factorio server.

    uv run python -m unittest discover tests

They need Docker and take a minute or two. Everything happens in a temporary copy of this
folder with a container, port, password and checkpoints of its own, so your factory and its
checkpoints are not touched, even while they are running.
"""

import asyncio
import contextlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from factorio_rcon import RCONClient
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

REPO = Path(__file__).resolve().parent.parent
NOT_COPIED = (
    ".git", ".venv", ".claude-code", ".fle", ".mcp.json", ".env", "docs", "rconpw", "saves",
    "server-settings.json",
)

SERVICE = "factorio_0"


def free_port(kind):
    with socket.socket(socket.AF_INET, kind) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def compose(*args):
    return subprocess.run(
        ["docker", "compose", *args],
        cwd=copy, env=environment, check=True, capture_output=True, text=True,
    )


def setUpModule():
    global copy, environment, rcon_port
    folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    unittest.addModuleCleanup(folder.cleanup)
    copy = Path(folder.name).resolve() / "copy"
    shutil.copytree(REPO, copy, ignore=shutil.ignore_patterns(*NOT_COPIED))
    subprocess.run([sys.executable, "setup_local.py"], cwd=copy, check=True, capture_output=True)

    rcon_port = free_port(socket.SOCK_STREAM)
    environment = {
        **os.environ,
        "COMPOSE_PROJECT_NAME": f"fle-patches-test-{rcon_port}",
        "GAME_PORT": str(free_port(socket.SOCK_DGRAM)),
        "RCON_PORT": str(rcon_port),
    }

    for name in ("saves", ".fle/data/_screenshots", "mods"):
        (copy / name).mkdir(parents=True, exist_ok=True)
        (copy / name).chmod(0o777)  # on Linux the container writes as a user of its own
    unittest.addModuleCleanup(compose, "down", "-t", "1")
    compose("up", "-d", "--wait")


def lua(script):
    """Run Lua in the game over a connection of our own."""
    password = (copy / "config" / "rconpw").read_text()
    with contextlib.closing(RCONClient("127.0.0.1", rcon_port, password)) as client:
        return client.send_command("/sc " + " ".join(script.split()))


@contextlib.asynccontextmanager
async def mcp_server():
    """Start the MCP server like Claude Code does. The first tool call empties the world."""
    server = StdioServerParameters(
        command=sys.executable, args=["run_mcp.py"], cwd=copy, env=environment
    )
    with open(copy / "mcp.log", "a") as log:
        async with stdio_client(server, errlog=log) as streams, ClientSession(*streams) as session:
            await session.initialize()

            async def call(tool, **arguments):
                limit = timedelta(minutes=2)  # or a cut connection would let it wait forever
                return (await session.call_tool(tool, arguments, limit)).content[0].text

            async def read(uri):
                return (await session.read_resource(uri)).contents[0].text

            session.call, session.read = call, read
            yield session


class Server(unittest.TestCase):
    def test_an_open_game_port_needs_user_verification(self):
        config = json.loads(compose("config", "--format", "json").stdout)
        ports = config["services"][SERVICE]["ports"]
        self.assertEqual([port["host_ip"] for port in ports], ["127.0.0.1", "127.0.0.1"])

        settings = (copy / "config" / "server-settings.json").read_text(encoding="utf-8")
        self.assertIs(json.loads(settings)["require_user_verification"], False)

        # The server can't run without a password either, so this also ends if it isn't refused.
        password = copy / "config" / "rconpw"
        self.addCleanup(password.write_bytes, password.read_bytes())
        password.write_bytes(b"")
        with self.assertRaises(subprocess.CalledProcessError) as refused:
            compose("run", "--rm", "-T", "-e", "GAME_ADDRESS=0.0.0.0", SERVICE)
        self.assertIn("require_user_verification", refused.exception.stderr)

    def test_other_projects_with_fle_do_not_find_the_server(self):
        # FLE connects to every container that this command lists, and empties its world.
        command = ["docker", "ps", "--filter", "name=factorio_", "--format", "{{.Ports}}"]
        listed = subprocess.run(command, check=True, capture_output=True, text=True).stdout
        self.assertNotIn(f":{rcon_port}->", listed)


class Windows(unittest.IsolatedAsyncioTestCase):
    async def test_only_one_can_use_the_server(self):
        place = 'game.surfaces[1].create_entity{name = "iron-chest", position = {0.5, 5.5}, force = "player"}'
        count = 'rcon.print(game.surfaces[1].count_entities_filtered{name = "iron-chest"})'
        lua("game.tick_paused = false")  # the first command only shows a warning in a new world
        lua(place)
        async with mcp_server() as second:
            async with mcp_server() as first:
                self.assertEqual(lua(count), "1")  # opening a window does not touch the world
                self.assertIn(f":{rcon_port}", await first.read("fle://status"))
                lua(place)
                for answer in (await second.read("fle://status"), await second.call("reconnect")):
                    self.assertIn("another Claude Code window", answer)
                self.assertEqual(lua(count), "1")
                self.assertIn("still here", await first.call("execute", code="print('still here')"))
            self.assertIn("Connected", await second.call("reconnect"))


class Checkpoints(unittest.IsolatedAsyncioTestCase):
    async def test_buildings_beyond_500_tiles_come_back(self):
        columns = "-1500.5 -670.5 -510.5 -490.5 -300.5"
        chests = (
            'local x = {} for _, chest in pairs(game.surfaces[1].find_entities_filtered{name = "iron-chest"}) '
            'do table.insert(x, chest.position.x) end table.sort(x) rcon.print(table.concat(x, " "))'
        )
        async with mcp_server() as mcp:
            await mcp.read("fle://status")
            for x in columns.split():
                lua(f'game.surfaces[1].create_entity{{name = "iron-chest", position = {{{x}, 0.5}}, force = "player"}}')
            self.assertEqual(lua(chests), columns)
            self.assertIn("Saved", await mcp.call("commit", tag_name="far"))
            report = await mcp.call("restore", ref="far")
            self.assertEqual(lua(chests), columns)
            self.assertIn("5 buildings are back", report)

        # A restarted server has not generated the land under the farthest chest yet.
        await asyncio.to_thread(compose, "restart", "-t", "1")
        await asyncio.to_thread(compose, "up", "-d", "--wait")
        async with mcp_server() as mcp:
            await mcp.read("fle://status")
            self.assertEqual(lua(chests) or "", "")
            report = await mcp.call("restore", ref="far")
            self.assertEqual(lua(chests), columns)
            self.assertIn("5 buildings are back", report)

    async def test_a_server_that_starts_from_a_save_works(self):
        async with mcp_server() as mcp:
            await mcp.read("fle://status")
        # Factorio can't save functions, so FLE's have to go first. The rest of its data stays.
        lua(
            """local seen = {}
            local function clean(t)
                seen[t] = true
                for key, value in pairs(t) do
                    if type(value) == "function" then t[key] = nil
                    elseif type(value) == "table" and not seen[value] then clean(value) end
                end
            end
            clean(storage) game.server_save("fle")"""
        )
        save = copy / "saves" / "fle.zip"
        self.addCleanup(save.unlink)
        for _ in range(100):
            if save.exists():
                break
            await asyncio.sleep(0.1)
        await asyncio.to_thread(compose, "restart", "-t", "1")
        await asyncio.to_thread(compose, "up", "-d", "--wait")
        self.assertNotEqual(lua("rcon.print(table_size(storage.__lua_script_checksums))"), "0")
        async with mcp_server() as mcp:
            await mcp.read("fle://status")
            place = "print(place_entity(Prototype.StoneFurnace, position=Position(x=3, y=3)).position)"
            self.assertIn("x=3.0, y=3.0", await mcp.call("execute", code=place))
            self.assertIn("Saved", await mcp.call("commit", tag_name="from-a-save"))

    async def test_settings_come_back(self):
        build = """
            local surface, force = game.surfaces[1], "player"
            for x, kind in pairs({[0.5] = "input", [4.5] = "output"}) do
                surface.create_entity{name = "underground-belt", position = {x, 0.5}, direction = 4, type = kind, force = force}
            end
            local splitter = surface.create_entity{name = "splitter", position = {8.5, 1}, direction = 4, force = force}
            splitter.splitter_filter, splitter.splitter_output_priority = {name = "coal"}, "left"
            local inserter = surface.create_entity{name = "inserter", position = {10.5, 0.5}, force = force}
            inserter.use_filters = true
            inserter.set_filter(1, {name = "stone"})
            surface.create_entity{name = "lab", position = {14.5, 0.5}, force = force}.get_module_inventory().insert{name = "speed-module", count = 2}
            surface.create_entity{name = "storage-tank", position = {18.5, 0.5}, force = force}.insert_fluid{name = "water", amount = 900}
            surface.create_entity{name = "iron-chest", position = {22.5, 0.5}, force = force}.get_inventory(1).set_bar(3)
            surface.create_entity{name = "storage-chest", position = {24.5, 0.5}, force = force}.insert{name = "coal", count = 60}
        """
        read = """
            local function find(name) return game.surfaces[1].find_entities_filtered{name = name}[1] end
            local exit = game.surfaces[1].find_entity("underground-belt", {4.5, 0.5})
            local splitter = find("splitter")
            rcon.print(serpent.line{
                exit.belt_to_ground_type, exit.neighbours.position.x,
                splitter.splitter_filter.name, splitter.splitter_output_priority,
                find("inserter").get_filter(1).name, find("lab").get_module_inventory().get_item_count("speed-module"),
                find("storage-tank").get_fluid_count("water"), find("iron-chest").get_inventory(1).get_bar(),
                find("storage-chest").get_item_count("coal")
            })
        """
        settings = '{"output", 0.5, "coal", "left", "stone", 2, 900, 3, 60}'
        async with mcp_server() as mcp:
            await mcp.read("fle://status")
            lua(build)
            self.assertEqual(lua(read), settings)
            await mcp.call("commit", tag_name="settings")
            await mcp.call("restore", ref="settings")
            self.assertEqual(lua(read), settings)

    async def test_variables_come_back(self):
        define = """
import math
from collections import Counter, namedtuple
count = 42
ore = 'iron'
rows = [Position(x=1, y=2), 3]
drills = {'coal': 7}
furnace = place_entity(Prototype.StoneFurnace, position=Position(x=3, y=3))
def double(number):
    return math.floor(number * 2)
Spot = namedtuple('Spot', 'x y')
spot = Spot(1, 2)
endless = (i for i in rows)
"""
        show = "print(count, ore, rows, drills, furnace.position, double(4), Counter('aab')['a'])"
        shown = "(42, 'iron', [Position(x=1.0, y=2.0), 3], {'coal': 7}, Position(x=3.0, y=3.0), 8, 2)"
        async with mcp_server() as mcp:
            await mcp.call("execute", code=define)
            answer = await mcp.call("commit", tag_name="variables")
            await mcp.call("execute", code="count = 43\nrows.append(4)\nlater = 5")
            report = await mcp.call("restore", ref="variables")
            self.assertIn(shown, await mcp.call("execute", code=show))
            self.assertIn("NameError", await mcp.call("execute", code="print(later)"))
            self.assertIn("cannot be saved: Spot, spot, endless.", answer)
            self.assertIn("undefined now: spot, endless, later.", report)

        async with mcp_server() as mcp:  # and after a restart of the MCP server
            await mcp.read("fle://status")
            self.assertIn("count, ore, rows", await mcp.call("restore", ref="variables"))
            self.assertIn(shown, await mcp.call("execute", code=show))


    async def test_any_name_works(self):
        async with mcp_server() as mcp:
            await mcp.read("fle://status")
            for name, tag in (("Phase 3: 4.1 done?", "Phase-3-4.1-done"), ('a<b>|"c"', "a-b-c")):
                with self.subTest(name):
                    self.assertIn(f"'{tag}'", await mcp.call("commit", tag_name=name))
                    self.assertIn(f"{tag}: ", await mcp.call("list_tags"))
                    for ref in (name, tag):
                        self.assertIn("Successfully restored", await mcp.call("restore", ref=ref))
            self.assertIn("Not saved", await mcp.call("commit", tag_name=".."))
        self.assertNotIn("Error restoring files", (copy / "mcp.log").read_text(encoding="utf-8"))


class Execute(unittest.IsolatedAsyncioTestCase):
    async def test_a_misspelled_function_stops_the_code(self):
        call = "place_entitty(Prototype.StoneFurnace, position=Position(x=5, y=5))"
        async with mcp_server() as mcp:
            for lines in ([call], ["for i in range(3):", f"    {call}"]):
                code = "\n".join([*lines, "print('3 furnaces placed')"])
                with self.subTest(code):
                    output = await mcp.call("execute", code=code)
                    self.assertIn("NameError: name 'place_entitty' is not defined", output)
                    self.assertNotIn("furnaces placed", output)

    async def test_variables_keep_what_a_statement_changes(self):
        define = """
x, y, item, count, old = 0, 0, 0, 0, 0
def bump():
    global count
    count += 1
    return count
"""
        change = """
x, y = 5, 6
x, y = y, x
for item in ('belt', 'pipe'):
    first, *rest = item
number = bump()
del old
"""
        show = "print(x, y, item, first, rest, number, count)"
        async with mcp_server() as mcp:
            await mcp.call("execute", code=define)
            for code in (change + show, show):  # in the same call and in the next one
                output = await mcp.call("execute", code=code)
                self.assertIn("(6, 5, 'pipe', 'p', ['i', 'p', 'e'], 1, 1)", output)
            self.assertIn("NameError", await mcp.call("execute", code="print(old)"))
            output = await mcp.call("execute", code="x, nearest = 1, 2")
            self.assertIn("Cannot redefine 'nearest'", output)
            await mcp.call("execute", code="x = 0\nfor y in (2, 1, 0):\n    x += 1\n    1 / y")
            self.assertIn("(3, 0)", await mcp.call("execute", code="print(x, y)"))

    async def test_break_and_continue_skip_the_rest_of_the_loop(self):
        code = """
steps = []
for i in range(6):
    if i == 1:
        continue
    try:
        if i == 2:
            continue
        if i == 4:
            break
    except ValueError:
        pass
    else:
        steps.append('else')
    finally:
        steps.append('finally')
        steps.append(i)
    steps.append('end')
for x in range(3):
    for y in range(3):
        if x * y == 2:
            break
    else:
        continue
    steps.append((x, y))
    break
print(steps)
"""
        python = {}
        exec(code.replace("print(steps)", ""), python)
        async with mcp_server() as mcp:
            self.assertIn(str(python["steps"]), await mcp.call("execute", code=code))

    async def test_functions_work_like_in_python(self):
        define = """
from contextlib import contextmanager
from copy import deepcopy
@contextmanager
def step(name, *, times=2):
    print('start', name, sep=': ')
    yield deepcopy([name] * times)
def counter():
    count = 0
    def add():
        nonlocal count
        count += 1
        return count
    return add
add = counter()
"""
        async with mcp_server() as mcp:
            await mcp.call("execute", code=define)
            use = "add()\nwith step('belts') as names:\n    print(names, add())"
            output = await mcp.call("execute", code=use)
            self.assertIn("2: ('start', 'belts')\n3: (['belts', 'belts'], 2)", output)

    async def test_exit_only_ends_the_code(self):
        async with mcp_server() as mcp:
            output = await mcp.call("execute", code="print('before')\nexit()\nprint('after')")
            self.assertIn("before", output)
            self.assertNotIn("after", output)
            self.assertIn("still here", await mcp.call("execute", code="print('still here')"))

    async def test_view_code_shows_what_ran(self):
        async with mcp_server() as mcp:
            await mcp.call("execute", code="print('first')")
            await mcp.call("execute", code="print('second')")
            self.assertIn("print('first')", await mcp.call("view_code"))
            latest = await mcp.call("view_code", limit=1)
            self.assertIn("print('second')", latest)
            self.assertNotIn("print('first')", latest)

            await mcp.call("commit", tag_name="code")
            self.assertIn("No code ran", await mcp.call("view_code"))
            self.assertIn("print('first')", await mcp.call("view_code", ref="code"))
            await mcp.call("execute", code="print('third')")

        async with mcp_server() as mcp:  # the code outlives a restart of the MCP server
            self.assertIn("print('third')", await mcp.call("view_code"))


class Entities(unittest.IsolatedAsyncioTestCase):
    async def test_a_big_factory_fits_in_the_time_limit(self):
        build = """
            for x = -25, 24 do for y = -25, 24 do
                game.surfaces[1].create_entity{name = "iron-chest", position = {x + 0.5, y + 0.5}, force = "player"}
            end end
        """
        async with mcp_server() as mcp:
            await mcp.read("fle://status")
            lua(build)
            output = await mcp.call("execute", code="print(len(get_entities()))")
            self.assertIn("(2500,)", output)
            self.assertIn("output", json.loads(await mcp.read("fle://metrics")))

    async def test_the_filter_from_the_manual_works(self):
        code = """
place_entity(Prototype.StoneFurnace, position=Position(x=3, y=3))
craft_item(Prototype.IronChest)
place_entity(Prototype.IronChest, position=Position(x=6, y=3))
found = get_entities(prototype=Prototype.IronChest, position=Position(x=5, y=3), radius=10)
print([entity.name for entity in found])
"""
        async with mcp_server() as mcp:
            manual = await mcp.read("fle://api/manual/get_entities")
            self.assertIn("get_entities(prototype=Prototype.IronChest, radius=10)", manual)
            self.assertIn("(['iron-chest'],)", await mcp.call("execute", code=code))

    async def test_underground_belts_of_any_length(self):
        # The ends of a basic one are up to 5 tiles apart, those of an express one up to 9.
        build = """
            for name, x in pairs({["underground-belt"] = {0.5, 5.5}, ["express-underground-belt"] = {20.5, 29.5}}) do
                for i, kind in pairs({"input", "output"}) do
                    local belt = game.surfaces[1].create_entity{name = name, position = {x[i], 0.5}, direction = 4, type = kind, force = "player"}
                    if i == 1 then belt.get_transport_line(2).insert_at_back{name = "coal"} end
                end
            end
            game.tick_paused = true
        """
        self.addCleanup(lua, "game.tick_paused = false")
        async with mcp_server() as mcp:
            await mcp.read("fle://status")
            lua(build)
            for entrance, exit in ((0.5, 5.5), (20.5, 29.5)):
                middle = (entrance + exit) / 2
                for x, radius, is_input, coal in (
                    (middle, exit - middle + 1, True, 1), (entrance, 1, True, 1), (exit, 1, False, 0),
                ):
                    code = f"""
for group in get_entities(position=Position(x={x}, y=0.5), radius={radius}):
    for belt in getattr(group, 'belts', []):
        print(belt.is_input, belt.connected_to > 0, group.inventory.get('coal'))
"""
                    with self.subTest(code):
                        output = await mcp.call("execute", code=code)
                        self.assertEqual(re.findall(r"\(.*\)", output), [f"({is_input}, True, {coal})"])


class Resources(unittest.IsolatedAsyncioTestCase):
    async def test_status_tells_whether_the_connection_works(self):
        async with mcp_server() as mcp:
            for attempt in ("first", "second"):
                with self.subTest(attempt):
                    self.assertTrue((await mcp.read("fle://status")).startswith("Connected"))
            await asyncio.to_thread(compose, "stop", "-t", "1")
            self.assertTrue((await mcp.read("fle://status")).startswith("Not connected"))
        await asyncio.to_thread(compose, "up", "-d", "--wait")

    async def test_recipes_come_from_the_game(self):
        async with mcp_server() as mcp:
            names = json.loads(await mcp.read("fle://prototypes"))
            self.assertIn("rocket-silo", names)
            cable = json.loads(await mcp.read("fle://recipe/copper-cable"))
            self.assertEqual(cable["ingredients"][0]["name"], "copper-plate")
            self.assertEqual(cable["results"][0]["amount"], 2)
            self.assertEqual(cable["energy_required"], 0.5)
            self.assertIn("iron-gear-wheel", await mcp.read("fle://recipe/iron-gear"))

    async def test_rendering_is_disabled(self):
        async with mcp_server() as mcp:
            await mcp.read("fle://status")
            for answer in (await mcp.call("render"), await mcp.read("fle://render/0/0/30")):
                self.assertIn("Rendering is disabled", answer)

    async def test_nothing_recommends_a_disabled_tool(self):
        async with mcp_server() as mcp:
            tools = {tool.name: tool.description for tool in (await mcp.list_tools()).tools}
            tutorial = (await mcp.get_prompt("tutorial")).messages[0].content.text
        self.assertIn("fle://api/manual", tools["execute"])
        self.assertIn("`view_code`", tutorial)
        for disabled in ("ls", "man", "cat", "find", "grep", "render"):
            with self.subTest(disabled):
                self.assertNotIn(f"`{disabled}`", tools["execute"] + tutorial)

    async def test_every_method_has_a_manual(self):
        async with mcp_server() as mcp:
            methods = json.loads(await mcp.read("fle://api/manual"))["tools"]
            self.assertIn("score", methods)
            for method in methods:
                with self.subTest(method):
                    self.assertIn(method, await mcp.read(f"fle://api/manual/{method}"))
                    self.assertNotIn("Error", await mcp.call("execute", code=method))

    async def test_agents_can_read_the_manuals(self):
        # In background agents Claude Code keeps MCP tools, but not its ReadMcpResourceTool.
        async with mcp_server() as mcp:
            manual = await mcp.call("read_resource", uri="fle://api/manual/place_entity")
            self.assertIn("# place_entity", manual)
            self.assertIn("fle://api/manual/{method}", await mcp.call("read_resource"))
            offered = {tool.name for tool in (await mcp.list_tools()).tools}
        for file in (REPO / ".claude" / "agents").glob("*.md"):
            with self.subTest(file.name):
                named = set(re.findall(r"mcp__factorio-fle__(\w+)", file.read_text(encoding="utf-8")))
                self.assertIn("read_resource", named)
                self.assertLessEqual(named, offered)


if __name__ == "__main__":
    unittest.main()
