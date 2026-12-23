"""Runtime patches for factorio-learning-environment (FLE) 0.4.3.

run_mcp.py starts the MCP server from this module instead of from FLE directly, so
`uv sync` on a fresh clone is enough to get the tools CLAUDE.md describes and nothing
inside .venv has to be edited by hand. The patches rely on FLE internals, which is why
pyproject.toml pins the exact version: go through this file again before raising it.
"""

import ast
import asyncio
import base64
import builtins
import contextlib
import copyreg
import ctypes
import difflib
import functools
import importlib
import inspect
import json
import marshal
import os
import pickle
import re
import select
import socket
import struct
import subprocess
import sys
import threading
import time
import types
import zlib
from pathlib import Path

if sys.platform == "win32":
    import msvcrt
else:
    import fcntl

import factorio_rcon
import fastmcp
import gym
from dulwich.refs import check_ref_format

import fle.commons.cluster_ips
import fle.env.instance
from fle.commons.models.achievements import ProductionFlows
from fle.commons.models.game_state import GameState
from fle.commons.models.serializable_function import SerializableFunction
from fle.env import Inventory
from fle.env.lua_manager import LuaScriptManager
from fle.env.namespace import FactorioNamespace
from fle.env.tools.agent.connect_entities import groupable_entities
from fle.env.tools.controller import Controller

ROOT = Path(__file__).resolve().parent
EXECUTE_TIMEOUT = 60  # seconds one execute() call may run
STOP_TIMEOUT = 10  # seconds to wait for timed-out code to stop
CONNECT_TIMEOUT = 30  # seconds to wait for the server to accept a new connection
CLAIM_TIMEOUT = 5  # seconds to wait for an MCP server that is shutting down, as after /mcp
DEFAULT_RADIUS = 30  # tiles get_entities() scans when no radius is given
ENTITIES_PER_MESSAGE = 2000  # how many entities of a checkpoint go into one RCON answer


# --- Long answers: reading one took a minute, see get_entities() in a big factory --------


def _receive_packets(self):
    """Read one answer. It starts with its length, so there is no need to look for its end.

    The library goes through it byte by byte, in a time that grows with the square of the length.
    """
    data, size = bytearray(), 4
    while len(data) < size:
        part = self.rcon_socket.recv(min(size - len(data), 65536))
        if not part:
            raise factorio_rcon.RCONClosed("The RCON server closed the connection")
        data += part
        if len(data) == 4:
            size += int.from_bytes(data, "little")
    id, type = struct.unpack_from("<ii", data, 4)
    return [types.SimpleNamespace(id=id, type=type, body=data[12:-2].decode())]


factorio_rcon.RCONClient.receive_packets = _receive_packets


# --- Splitters: get_entities() never returned next to one that carried items -----------


class _LaneInventories(list):
    """The item counts of a splitter, one entry per lane.

    get_entities() runs `inventory += lane` while it loops over that same list, which
    never ends once a lane holds items. Ignoring += ends the loop and keeps the lanes.
    """

    def __iadd__(self, lane):
        return self


_clean_response = Controller.clean_response


def _clean_response_with_lanes(self, response):
    cleaned = _clean_response(self, response)
    if isinstance(cleaned.get("inventory"), list):
        cleaned["inventory"] = _LaneInventories(
            lane if isinstance(lane, dict) else {} for lane in cleaned["inventory"]
        )
    return cleaned


Controller.clean_response = _clean_response_with_lanes


# --- Underground belts: get_entities() failed next to them, or left them out ------------

_construct_belt_groups = groupable_entities.construct_belt_groups


def _group_belts(belts, prototype):
    """Group connected belts, whatever the length of the underground belts among them.

    FLE looks for the other end within 4 tiles, but it can be up to 9 tiles away, or outside
    the area. That ended in a KeyError. The game knows which ends belong together, so lead
    FLE straight there, or nowhere when the other end is missing.
    """
    ends = {belt.id: belt for belt in belts if getattr(belt, "connected_to", None)}
    fields = ("input_position", "output_position", "is_input")
    real = {id: {field: getattr(belt, field) for field in fields} for id, belt in ends.items()}
    for belt in ends.values():
        side = "output_position" if belt.is_input else "input_position"
        setattr(belt, side, ends.get(belt.connected_to, belt).position)
        belt.is_input = False  # FLE only searches for the exit of an entrance
    try:
        return _construct_belt_groups(belts, prototype)
    finally:
        for id, belt in ends.items():
            vars(belt).update(real[id])


def _join_underground_belts(groups):
    """Show an underground belt as one belt when both of its ends are in the group.

    FLE's version left the belt out when only the entrance had items on the right lane, and
    counted the right lane of the exit twice.
    """
    for group in groups:
        by_id = {belt.id: belt for belt in group.belts}
        belts = []
        for belt in group.belts:
            other = by_id.get(getattr(belt, "connected_to", None))
            if other is None:
                belts.append(belt)
            elif belt.output_position == other.position:  # this is the entrance
                lanes = [
                    {lane: Inventory(**end.inventory.get(lane, {})) for lane in ("left", "right")}
                    for end in (belt, other)
                ]
                changes = {
                    "is_input": True,
                    "is_terminus": other.is_terminus,
                    "energy": belt.energy + other.energy,
                    "health": min(belt.health, other.health),
                    "inventory": {lane: lanes[0][lane] + lanes[1][lane] for lane in lanes[0]},
                }
                belts.append(belt.model_copy(update=changes))

        # The same inputs and outputs as in FLE's version.
        at = {belt.position: belt for belt in belts}
        group.inputs = [belt for belt in group.inputs if belt not in belts] + [
            belt
            for belt in belts
            if belt.is_source
            and getattr(at.get(belt.input_position), "output_position", None) != belt.position
        ]
        group.outputs = [belt for belt in group.outputs if belt not in belts] + [
            belt
            for belt in belts
            if belt.is_terminus
            and getattr(at.get(belt.output_position), "input_position", None) != belt.position
        ]
        group.belts = belts
    return groups


groupable_entities.construct_belt_groups = _group_belts
groupable_entities.consolidate_underground_belts = _join_underground_belts


# --- Checkpoints: FLE only saved what was within 500 tiles of the spawn ----------------


def _lua(instance, script):
    """Run Lua in the game and return the value it returns.

    The game compresses the answer, which is a few megabytes for a big factory.
    """
    code = " ".join(script.split())  # an RCON command can't contain line breaks
    answer = instance.rcon_client.send_command(
        "/sc rcon.print(helpers.encode_string(helpers.table_to_json("
        f"{{pcall(function() {code} end)}})))"
    )
    if not answer:
        raise RuntimeError("the game did not answer")
    ok, *result = json.loads(zlib.decompress(base64.b64decode(answer)))
    if not ok:
        raise RuntimeError(*result)
    return result[0] if result else None


# FLE's own function still collects the entities, this tells it how far to look. Searching
# the whole map is no option: that takes minutes, even when there is nothing on it.
# FLE leaves out how a building is set up, so that is added to what it returns.
_READ_WORLD = """
local character = storage.agent_characters[1]
local distance, entities = 500, {}
for _, filter in pairs({{force = character.force}, {name = "item-on-ground"}}) do
    for _, entity in pairs(character.surface.find_entities_filtered(filter)) do
        distance = math.max(distance, math.abs(entity.position.x), math.abs(entity.position.y))
        if entity.unit_number then entities[entity.unit_number] = entity end
    end
end
saved_world = storage.actions.save_entity_state(1, distance + 1, false, false, true)
local properties = {
    ["assembling-machine"] = {"mirroring"},
    ["inserter"] = {"use_filters", "inserter_filter_mode", "inserter_stack_size_override"},
    ["rocket-silo"] = {"rocket_parts"},
    ["splitter"] = {"splitter_filter", "splitter_input_priority", "splitter_output_priority"}
}
local function read_setup(entity)
    local setup = {properties = {}, filters = {}, items = {}}
    for _, name in pairs(properties[entity.type] or {}) do setup.properties[name] = entity[name] end
    if entity.type == "inserter" then
        for i = 1, entity.filter_slot_count do setup.filters[tostring(i)] = entity.get_filter(i) end
    end
    for i = 1, entity.get_max_inventory_index() do
        local inventory = entity.get_inventory(i)
        if inventory then
            setup.items[tostring(i)] = inventory.get_contents()
            if i == 1 and inventory.supports_bar() then setup.limit = inventory.get_bar() end
        end
    end
    setup.exit = entity.type == "underground-belt" and entity.belt_to_ground_type == "output"
    return setup
end
for _, state in pairs(saved_world) do
    local entity = entities[state.entity_number]
    if entity and entity.prototype.items_to_place_this then
        local ok, setup = pcall(read_setup, entity)
        state.setup = ok and setup or nil
    end
end
return #saved_world
"""

# FLE's own function also builds everything again, with three things done before it runs:
# - FLE's reset skips some kinds of buildings. They would stand there twice after this.
# - A restarted server has only generated 800 tiles around the spawn, so the land under
#   buildings farther out is generated first.
# - One entity that the game refuses to create stops the function halfway, so ghosts and the
#   like are left out. A building is what an item places, except for FLE's own placeholders.
_BUILD_WORLD = """
local surface, force = storage.agent_characters[1].surface, storage.agent_characters[1].force
for _, entity in pairs(surface.find_entities_filtered({force = force})) do
    if entity.valid and entity.type ~= "character" then entity.destroy() end
end
local known, buildings, incomplete = {}, {}, {}
for _, state in pairs(helpers.json_to_table(helpers.decode_string("%s"))) do
    local prototype = prototypes.entity[state.name]
    local building = prototype and prototype.items_to_place_this
        and prototype.type ~= "simple-entity-with-owner"
    if building or state.name == "character" or state.name == "item-on-ground" then
        table.insert(known, state)
        surface.request_to_generate_chunks(state.position, 1)
    end
    if building or not prototype then table.insert(buildings, state) end
end
surface.force_generate_chunk_requests()
local complete, problem = pcall(storage.actions.load_entity_state, 1, helpers.table_to_json(known))
local function set_up(entity, state)
    local setup = state.setup or {}
    if setup.exit then
        entity.destroy()
        entity = surface.create_entity({
            name = state.name, position = state.position, direction = state.direction,
            type = "output", force = force
        })
    end
    for name, value in pairs(setup.properties or {}) do entity[name] = value end
    for i, filter in pairs(setup.filters or {}) do entity.set_filter(tonumber(i), filter) end
    for i, items in pairs(setup.items or {}) do
        local inventory = entity.get_inventory(tonumber(i))
        for _, item in pairs(items) do
            local present = inventory.get_item_count({name = item.name, quality = item.quality})
            item.count = item.count - present
            if item.count > 0 then inventory.insert(item) end
        end
    end
    if setup.limit then entity.get_inventory(1).set_bar(setup.limit) end
    for _, fluid in pairs(state.fluid_box or {}) do entity.insert_fluid(fluid) end
end
for _, state in pairs(buildings) do
    local entity = prototypes.entity[state.name] and surface.find_entity(state.name, state.position)
    local ok, reason = false, "is missing"
    if entity then ok, reason = pcall(set_up, entity, state) end
    if not ok then
        local place = " at (" .. state.position.x .. ", " .. state.position.y .. ") "
        table.insert(incomplete, state.name .. place .. reason)
    end
end
return {buildings = #buildings, incomplete = incomplete, problem = not complete and problem or nil}
"""


def _unpack(value):
    """Undo how FLE's Lua packs values: text in quotes, numbers as text, lists from "1"."""
    if isinstance(value, dict):
        return {key: _unpack(item) for key, item in value.items()}
    if isinstance(value, list):
        return {str(i): _unpack(item) for i, item in enumerate(value, 1)}
    if isinstance(value, str):
        with contextlib.suppress(ValueError):
            return json.loads(value)
    return value


def _save_world(instance, **_options):
    """Read every building on the map, in the same format as FLE's own checkpoints."""
    count = _lua(instance, _READ_WORLD)
    entities = []
    for first in range(1, count + 1, ENTITIES_PER_MESSAGE):
        last = first + ENTITIES_PER_MESSAGE - 1
        entities += _lua(instance, f"return {{table.unpack(saved_world, {first}, {last})}}")
    _lua(instance, "saved_world = nil")

    entities = [_unpack(entity) for entity in entities]
    for entity in entities:
        if entity["name"] == "character":
            entity["whole_map"] = True  # older checkpoints don't have this
    return base64.b64encode(zlib.compress(json.dumps(entities).encode())).decode()


def _listed(names):
    more = f" and {len(names) - 10} more" if len(names) > 10 else ""
    return ", ".join(names[:10]) + more


def _load_world(instance, world, **_options):
    """Build a checkpoint's entities again and leave a report about it for restore()."""
    try:
        result = _lua(instance, _BUILD_WORLD % world)
    except Exception as error:  # FLE would drop it and report success
        instance.restore_report = f"WARNING: its buildings did not come back: {error}"
        return
    incomplete = result["incomplete"]
    report = f"{result['buildings']} buildings are back."
    if incomplete:
        report = (
            f"WARNING: {len(incomplete)} of {result['buildings']} buildings did not come back "
            f"completely: {_listed(incomplete)}."
        )
    if "problem" in result:
        report += f" The game stopped with: {result['problem']}."
    entities = json.loads(zlib.decompress(base64.b64decode(world)))
    if not any(entity.get("whole_map") for entity in entities):
        report += (
            " WARNING: this older checkpoint only covers 500 tiles around the spawn, and it "
            "has no underground exits, filters, splitter priorities, modules or chest limits."
        )
    instance.restore_report = report


_setup_tools = LuaScriptManager.setup_tools


def _setup_tools_whole_map(self, instance):
    _setup_tools(self, instance)
    for namespace in instance.namespaces:
        namespace._save_entity_state = functools.partial(_save_world, instance)
        namespace._load_entity_state = functools.partial(_load_world, instance)


LuaScriptManager.setup_tools = _setup_tools_whole_map


# --- Saves: commit() and place_entity() failed after the server started from one --------

_init_action_checksums = LuaScriptManager.init_action_checksums


def _forget_scripts_of_a_save(self):
    """Let FLE load all its scripts again when the game has none of them.

    A save can't hold functions, but it does hold the list of scripts that were loaded when it
    was made. FLE trusted that list and skipped them, so the game lacked their functions.
    """
    self.rcon_client.send_command(
        "/sc if not storage.get_lua_script_checksums then storage.__lua_script_checksums = nil end"
    )
    return _init_action_checksums(self)


LuaScriptManager.init_action_checksums = _forget_scripts_of_a_save


# --- Variables: after a restore() most of those from earlier execute() calls were None --

# Two things pickle cannot save. An imported module only needs its name, and a building from
# place_entity() works without the script manager that FLE leaves in it but never uses.
copyreg.pickle(types.ModuleType, lambda module: (importlib.import_module, (module.__name__,)))
copyreg.pickle(LuaScriptManager, lambda manager: (type(None), ()))


def _variables(namespace):
    """Everything that earlier execute() calls defined, as the next call would see it."""
    return {
        name: value
        for name, value in {**vars(namespace), **namespace.persistent_vars}.items()
        if (not name.startswith("_") or name in namespace.persistent_vars)
        and name not in namespace._protected_names  # what FLE itself put there
        and getattr(value, "__module__", None) != __name__  # the batch helpers below
    }


def _save_variables(namespace):
    """Pack the variables for a checkpoint. Returns (packed, names that cannot be packed).

    FLE's own version turns down numbers, text, lists and dicts, and a namedtuple among the
    variables made it fail, so that commit() saved nothing.
    """
    saved, left_out = {}, []
    for name, value in _variables(namespace).items():
        if isinstance(value, types.FunctionType) and value.__globals__ is namespace._scope:
            if not (value.__closure__ or value.__kwdefaults__):  # it would lose those
                value = SerializableFunction(value)  # pickle can't save functions of our own
        try:
            pickle.loads(pickle.dumps(value))  # one that fails to load would lose them all
        except Exception:
            left_out.append(name)
        else:
            saved[name] = value
    return pickle.dumps(saved), left_out


fle.commons.models.game_state.filter_serializable_vars = lambda variables: {}

_load_namespace = FactorioNamespace.load


def _load_variables(self, saved):
    """Put back the variables of a checkpoint and add them to the report for restore().

    FLE sets a variable that is not in the checkpoint to None, and code went on with that.
    Here it is undefined again, so Python raises a NameError.
    """
    _load_namespace(self, saved)
    back, gone = [], []
    for name, value in _variables(self).items():
        if name in self.persistent_vars:
            back.append(name)
        elif value is None:  # functions of this session are still there
            gone.append(name)
            delattr(self, name)
    report = f" Variables that are back: {_listed(back) or 'none'}."
    if gone:
        report += (
            f" WARNING: not in this checkpoint, so undefined now: {_listed(gone)}. "
            "Set them again before you use them."
        )
    self.instance.restore_report += report


FactorioNamespace.load = _load_variables


# --- execute(): FLE did not run the code like Python does, and gave no error -------------
#
# It took loops, `if`, `try` and calls apart and ran the pieces itself. A call to a function
# that does not exist was skipped, `if ...: continue` still ran the rest of the loop body, and
# `x, y = 5, 6` was undone when x and y already existed. Now Python runs each statement.

FactorioNamespace._scope = {}  # where it runs, always the same one because functions keep it
FactorioNamespace._change_print_to_log = lambda self, node: node  # the scope has its own print()
builtins.exit = builtins.quit = sys.exit  # these also cut the connection to Claude Code


class _Returned(BaseException):
    """Carries the value of a `return` outside a function, which FLE allows."""


class _Rules(ast.NodeTransformer):
    """What FLE adds to Python on purpose, for the code outside of functions and classes."""

    def __init__(self, namespace):
        self.check_name = namespace._check_protected  # raises for the names of FLE itself

    def visit_Assign(self, node):
        for target in getattr(node, "targets", None) or [node.target]:
            for part in ast.walk(target):
                if isinstance(part, ast.Name) and isinstance(part.ctx, ast.Store):
                    self.check_name(part.id)
        return node

    visit_AnnAssign = visit_AugAssign = visit_Assign

    def visit_FunctionDef(self, node):
        self.check_name(node.name)
        return node

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        return node

    def visit_Return(self, node):
        value = node.value or ast.Constant(None)
        return ast.Raise(ast.Call(ast.Name("__returned__", ast.Load()), [value], []))


def _execute_node(self, node, eval_dict):
    """Let Python run a statement, and store every variable that it changes.

    FLE puts the stored variables back after each statement, so a change that is not stored
    is undone.
    """
    scope = self._scope
    scope.clear()
    scope.update(eval_dict, print=self.log, __returned__=_Returned)
    self.line_value = node.lineno
    try:
        for part in ast.walk(node):
            if isinstance(part, ast.ExceptHandler) and not part.type:
                part.type = ast.Name("Exception", ast.Load())  # `except:` would catch _Stopped
        node = ast.fix_missing_locations(_Rules(self).visit(node))
        exec(compile(ast.Module([node], []), "file", "exec"), scope)
    except _Returned as result:
        return "RETURN", result.args[0]
    finally:  # also when the code fails or runs out of time
        for name in {*eval_dict, *scope} - self._protected_names:
            if name.startswith("__"):
                continue
            if name not in scope:
                self.persistent_vars.pop(name, None)
                vars(self).pop(name, None)
            elif name not in eval_dict or scope[name] is not eval_dict[name]:
                self.persistent_vars[name] = scope[name]
                if not name.startswith("_"):  # those can be names of FLE's own
                    setattr(self, name, scope[name])
        eval_dict.clear()
        eval_dict.update(scope)
    return True


FactorioNamespace.execute_node = _execute_node


def _function_in_scope(namespace, function):
    """Let a function from a checkpoint use the variables of the code around it.

    FLE gives it a copy of them for each call, so what it changed with `global` was lost.
    """
    code = marshal.loads(function.code_bytes)
    return types.FunctionType(code, namespace._scope, function.name, function.defaults)


SerializableFunction.reconstruct = staticmethod(_function_in_scope)

_log = FactorioNamespace.log


def _log_with_line(self, *args, sep=None, end=None, flush=None):
    """Print, and note the line of the statement that does so. In a loop that is not its first."""
    frame = sys._getframe(1)
    while frame and (frame.f_code.co_filename, frame.f_code.co_name) != ("file", "<module>"):
        frame = frame.f_back
    if frame:
        self.line_value = frame.f_lineno
    _log(self, *args)


FactorioNamespace.log = _log_with_line


# --- RCON password: FLE hardcodes "factorio", the server takes it from config/rconpw ----


def _rcon_password():
    """Read the password like docker-compose.yml does: only the printable characters."""
    try:
        content = (ROOT / "config" / "rconpw").read_bytes()
    except FileNotFoundError:
        raise SystemExit(
            "config/rconpw is missing. Create it with `uv run python setup_local.py`, then "
            "start the server with `docker compose up -d --wait`."
        ) from None
    return re.sub(rb"[^!-~]", b"", content).decode()


fle.env.instance.RCON_PASSWORD = _rcon_password()


# --- Factorio server: FLE connected to every container with "factorio_" in its name -----


def _find_server():
    """Find the server of this project's docker-compose.yml, in the form that FLE expects.

    FLE took the one with the lowest port, and connecting also empties the world. So with two
    servers on one computer it failed on the password of the other one, or emptied both.
    """
    command = ["docker", "compose", "port", "factorio_0", "27015"]
    try:
        # Without DEVNULL Docker would share the stdin that carries the messages of Claude Code.
        found = subprocess.run(
            command, cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True,
            encoding="utf-8", errors="replace",
        )
    except FileNotFoundError:
        raise RuntimeError("the docker command was not found. Is Docker installed?") from None
    if found.returncode != 0:
        raise RuntimeError(
            "the server of this project is not running. Start it with `docker compose up -d "
            f"--wait`. Docker says: {found.stderr.strip()}"
        )
    return ["127.0.0.1"], [], [int(found.stdout.strip().rpartition(":")[2])]


fle.commons.cluster_ips.get_local_container_ips = _find_server


# --- Import FLE's MCP server -----------------------------------------------------------
#
# The import used to connect to Factorio, so just opening Claude Code emptied the world. That
# connection was only there for fle://metrics. Now the first tool that needs one connects.
# FLE also still passes `dependencies` to FastMCP, which is deprecated since 2.11.4.

_FastMCP, _make = fastmcp.FastMCP, gym.make
fastmcp.FastMCP = lambda *args, dependencies=None, **kwargs: _FastMCP(*args, **kwargs)
gym.make = lambda *args, **kwargs: types.SimpleNamespace(reset=lambda: None)
try:
    from fle.env.protocols._mcp import mcp
finally:
    fastmcp.FastMCP, gym.make = _FastMCP, _make

from fle.env.protocols._mcp import prompts, resources, tools, unix_tools, version_control  # noqa: E402, F401
from fle.env.protocols._mcp.init import state  # noqa: E402
from fle.env.protocols._mcp.repository import FactorioMCPRepository  # noqa: E402


def _replace_tool(function):
    """Register `function` instead of the FLE tool that has the same name."""
    mcp.remove_tool(function.__name__)
    return mcp.tool(function)


def _replace_resource(function):
    """Let the FLE resource that has the same name run `function`."""
    resource = getattr(resources, function.__name__)
    resource.fn = function
    resource.description = inspect.getdoc(function) or resource.description
    return function


# --- Batch helpers and a safe default radius inside execute() --------------------------


def _install_helpers(ns):
    """Add the helpers from CLAUDE.md to the namespace the agent's code runs in."""
    if getattr(ns, "_fast_helpers_installed", False):
        return

    scan = ns.get_entities

    def get_entities(entities=set(), position=None, radius=DEFAULT_RADIUS, prototype=None):
        # FLE's own default is 1000 tiles, enough to time out on a grown factory. And every
        # filter in its manual says `prototype=`, which FLE's function does not know.
        return scan(prototype or entities, position, radius)

    def place_line(proto, x1, y1, x2, y2, direction=None):
        """Place one entity per tile from (x1, y1) to (x2, y2)."""
        if x1 != x2 and y1 != y2:
            raise ValueError("place_line requires x1 == x2 or y1 == y2")
        dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
        if direction is None:
            if x1 == x2:
                direction = ns.Direction.UP if dy < 0 else ns.Direction.DOWN
            else:
                direction = ns.Direction.LEFT if dx < 0 else ns.Direction.RIGHT
        return [
            ns.place_entity(
                proto,
                position=ns.Position(x=x1 + i * dx, y=y1 + i * dy),
                direction=direction,
            )
            for i in range(int(abs(x2 - x1) + abs(y2 - y1)) + 1)
        ]

    def place_poles(x1, y1, x2, y2, step=7, proto=ns.Prototype.SmallElectricPole):
        """Place a pole every `step` tiles from (x1, y1) to (x2, y2), and one at the end."""
        if x1 != x2 and y1 != y2:
            raise ValueError("place_poles requires x1 == x2 or y1 == y2")
        dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
        length = abs(x2 - x1) + abs(y2 - y1)
        offsets = [i * step for i in range(int(length // step) + 1)]
        if offsets[-1] != length:
            offsets.append(length)
        return [
            ns.place_entity(proto, position=ns.Position(x=x1 + i * dx, y=y1 + i * dy))
            for i in offsets
        ]

    def place_underground_pair(
        pos_in, pos_out, direction, proto=ns.Prototype.UndergroundBelt
    ):
        """Place an underground entrance and its exit, both flowing in `direction`."""
        opposite = {
            ns.Direction.UP: ns.Direction.DOWN,
            ns.Direction.DOWN: ns.Direction.UP,
            ns.Direction.LEFT: ns.Direction.RIGHT,
            ns.Direction.RIGHT: ns.Direction.LEFT,
        }[direction]
        entrance = ns.place_entity(proto, position=pos_in, direction=direction)
        # FLE only places entrances. Rotating one that faces backwards makes the exit.
        backwards = ns.place_entity(proto, position=pos_out, direction=opposite)
        return entrance, ns.rotate_entity(backwards, direction)

    ns.get_entities = get_entities
    ns.place_line = place_line
    ns.place_poles = place_poles
    ns.place_underground_pair = place_underground_pair
    ns._fast_helpers_installed = True


# --- RCON connection and running code --------------------------------------------------


class _Stopped(BaseException):
    """Ends a timed-out execute() thread. Not an Exception, so agent code can't catch it."""


def _connection_ok(instance):
    """Check the RCON socket without a round trip.

    Between calls there is nothing to read from it. Something to read means the server
    closed the connection, or a late reply would be mistaken for the next answer.
    """
    if not instance.is_rcon_connected():
        return False
    readable, _, _ = select.select([instance.rcon_client.rcon_socket], [], [], 0)
    return not readable


def _open_connection(instance):
    """Replace the RCON connection, whatever state the old one is in.

    FLE's instance.reconnect() does nothing while the old socket is still open, and
    that is the state a timed-out call leaves behind.
    """
    client = instance.rcon_client
    client.timeout = CONNECT_TIMEOUT
    try:
        client.connect()  # closes the old socket first
    finally:
        client.timeout = None
    client.rcon_socket.settimeout(None)  # commit() and restore() can take minutes

    if client.send_command("/sc rcon.print(storage.actions ~= nil)") != "true":
        client.close()  # or the next call would find a connection that looks fine
        raise RuntimeError(
            "the Factorio server was restarted, so FLE's scripts and the current world are "
            "gone. Ask the user to restart the MCP server with /mcp, then restore() the "
            "latest checkpoint."
        )


def _ensure_connection(instance):
    """Reconnect if needed. Raises when there is no usable connection to be had."""
    if not _connection_ok(instance):
        _open_connection(instance)


def _claim_server():
    """Make this the only MCP server of the project that connects. Returns the file that it locks.

    Every Claude Code window starts one, and the world that the first window is building in
    would be emptied when the second one connects. The lock ends with the process, also after
    a crash.
    """
    path = ROOT / ".claude-code" / "connected.lock"
    path.parent.mkdir(exist_ok=True)
    file = os.open(path, os.O_RDWR | os.O_CREAT)
    deadline = time.monotonic() + CLAIM_TIMEOUT
    while True:
        try:
            if sys.platform == "win32":
                os.lseek(file, 1000, os.SEEK_SET)  # what is locked can't be read by others
                msvcrt.locking(file, msvcrt.LK_NBLCK, 1)
            else:
                fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except OSError:
            if time.monotonic() < deadline:
                time.sleep(0.2)
                continue
            os.lseek(file, 0, os.SEEK_SET)
            owner = os.read(file, 100).decode()
            os.close(file)
            raise RuntimeError(
                "another Claude Code window of this project is using the Factorio server "
                f"(process {owner}). Connecting empties the world, so only one window can use "
                "it. Ask the user to commit() in that window and close it, or to end that "
                "process if there is no such window. Then reconnect() and restore() work here."
            ) from None
    os.ftruncate(file, 0)
    os.lseek(file, 0, os.SEEK_SET)
    os.write(file, str(os.getpid()).encode())
    return file


async def _connect():
    """Connect if needed. Raises when there is no usable connection to be had."""
    if not state.active_server:
        claim = _claim_server()
        try:
            state.active_server = state.create_factorio_instance(0)
        except BaseException:
            os.close(claim)
            raise
        state.get_vcs()  # a new project gets its first checkpoint here, of the empty world
    _ensure_connection(state.active_server)
    return state.active_server


# FLE's version connects to each server twice and doesn't tell why it failed.
resources.initialize_session = lambda _context: _connect()


def _stop(worker, instance):
    """Stop timed-out code. Otherwise it keeps building and answering behind the agent's back."""
    deadline = time.monotonic() + STOP_TIMEOUT
    while worker.is_alive() and time.monotonic() < deadline:
        ctypes.pythonapi.PyThreadState_SetAsyncExc(
            ctypes.c_ulong(worker.ident), ctypes.py_object(_Stopped)
        )
        # The exception only arrives once Python code runs again, so also end any wait for a
        # reply. shutdown() does that on Linux and close() on Windows.
        with contextlib.suppress(OSError, AttributeError):
            instance.rcon_client.rcon_socket.shutdown(socket.SHUT_RDWR)
        with contextlib.suppress(OSError, AttributeError):
            instance.rcon_client.close()
        worker.join(0.5)


def _run(instance, code):
    """Run code in FLE's sandbox and return (output, timed out)."""
    outcome = []

    def target():
        namespace = instance.namespace
        variables = namespace.persistent_vars
        try:
            outcome.append(namespace.eval_with_timeout(code)[2])
            # After an error FLE goes back to the values from before the failed statement. The
            # buildings that it placed are still there, so keep what it stored about them too.
            namespace.persistent_vars = variables
        except Exception as error:  # e.g. a syntax error in the code
            outcome.append(f"{type(error).__name__}: {error}")
        except _Stopped:
            pass

    worker = threading.Thread(target=target, daemon=True)
    worker.start()
    worker.join(EXECUTE_TIMEOUT)
    timed_out = worker.is_alive()
    if timed_out:
        _stop(worker, instance)
    return outcome[0] if outcome else instance._extract_partial_output(), timed_out


# --- Code history: view_code() needs what execute() ran, without a checkpoint per call --


def _code_file(vcs):
    """The code that ran since the last commit(). A file, so it outlives the MCP server."""
    return Path(f"{vcs.instance_repo_dir}.py")


def _tag_name(name):
    """Replace what Git or Windows don't allow in the name of a checkpoint, such as spaces."""
    return "-".join(filter(None, re.split(r'[\s\x00-\x1f\x7f~^:?*\[\\<>|"]+', name)))


def _known_ref(vcs, ref):
    """Find a checkpoint by the name that commit() was given, by its real name or by its ID."""
    return ref if vcs.get_tag(ref) else _tag_name(ref)


# After a restore() FLE tries to put back files that it saved with the checkpoint, but fails
# on the first one and only logs that. There is just the code, and view_code() finds that.
FactorioMCPRepository.restore_files_from_commit = lambda self, commit_id: {}


def _record_code(vcs, call):
    with _code_file(vcs).open("a", encoding="utf-8") as file:
        file.write(f"# --- {time.strftime('%Y-%m-%d %H:%M:%S')}: {call}\n\n")


def _recorded_code(vcs):
    file = _code_file(vcs)
    return file.read_text(encoding="utf-8").strip() if file.exists() else ""


def _latest_calls(text, limit):
    """Shorten a text with recorded code to its latest calls."""
    start, *calls = re.split(r"(?m)^(?=# --- \d{4}-\d\d-\d\d \d\d:\d\d:\d\d: )", text)
    hidden = max(0, len(calls) - limit)
    if hidden:
        start += f"# Earlier calls left out: {hidden}. A higher limit shows them.\n\n"
    return start + "".join(calls[hidden:])


# --- MCP tools -------------------------------------------------------------------------


@_replace_tool
async def execute(code: str) -> str:
    """
    Run Python code in the Factorio environment. This does not save a checkpoint, use commit() for that.

    All API methods and types (e.g. Direction, Prototype) are already in the namespace, so there is no need to import them.

    fle://api/manual lists the methods, and fle://api/manual/{method} explains one of them. fle://status, fle://inventory, fle://position and fle://entities/{x}/{y}/{radius} show the current state. The read_resource tool can read all of these.

    Args:
        code: Python code to execute
    """
    # FLE saves the whole world, commits it and dumps it to /tmp after every call. On a
    # grown factory that took over two minutes per call, so this only runs the code.
    try:
        instance = await _connect()
    except Exception as error:
        return f"[not run] - no connection to the Factorio server: {error}"
    _install_helpers(instance.namespace)

    _record_code(state.get_vcs(), f"execute()\n{code}")
    output, timed_out = _run(instance, code)
    if not timed_out and _connection_ok(instance):
        return f"[fast-exec] - stdio:\n{output}"

    problem = (
        f"the code was stopped after {EXECUTE_TIMEOUT}s"
        if timed_out
        else "the RCON connection broke during this call"
    )
    try:
        _open_connection(instance)
        recovery = "RCON is connected again"
    except Exception as error:
        recovery = f"RCON did not reconnect: {error}"
    return (
        f"[interrupted] - {problem}. {recovery}. Part of the code may have run, so check "
        f"what was already placed before retrying. stdio:\n{output}"
    )


@_replace_tool
async def reconnect() -> str:
    """
    Open a new RCON connection to the Factorio server. Only the first connection of a session empties the world
    """
    try:
        if not state.active_server:
            await _connect()
            return "Connected to the Factorio server. This emptied the world, restore() brings a checkpoint back."
        _open_connection(state.active_server)
    except Exception as error:
        return f"Reconnect failed: {error}"
    return "Opened a new RCON connection. The world was not reset."


@_replace_tool
async def commit(tag_name: str, message: str = None) -> str:
    """
    Save the current game state as a checkpoint that restore() can return to

    Args:
        tag_name: Name to give this checkpoint. Spaces and characters like : become dashes.
        message: Optional message to describe this checkpoint
    """
    vcs = state.get_vcs()
    if not vcs:
        return "No active Factorio server connection. Use reconnect() first."
    tag = _tag_name(tag_name)
    if not check_ref_format(f"refs/tags/{tag}".encode()):
        return f"Not saved, '{tag_name}' can't be used as a name. Use letters, digits and dashes."
    instance = state.active_server
    try:
        _ensure_connection(instance)
    except Exception as error:
        return f"Not saved, there is no RCON connection: {error}"

    try:
        world = GameState.from_instance(instance)
        variables, left_out = _save_variables(instance.namespace)
        world.namespaces = [variables]
    except Exception as error:
        return f"Not saved, reading the world failed: {error}. Try again."
    if not _connection_ok(instance):
        return "Not saved, the RCON connection broke while reading the world. Try again."
    entities = json.loads(zlib.decompress(base64.b64decode(world.entities)))

    # FLE's version tags the last commit first and never moves a tag that is already on
    # disk. Without a commit per execute() that made tags point one checkpoint too early.
    commit_id = vcs.commit(world, message or tag_name, _recorded_code(vcs))
    _code_file(vcs).write_text("")  # from here on it is in the checkpoint
    details = f"(commit {commit_id[:8]}, {len(entities)} entities)"
    try:
        vcs.repo.refs.set_if_equals(f"refs/tags/{tag}".encode(), None, commit_id.encode())
        vcs.tag_commit(tag, commit_id)
        result = f"Saved current state as '{tag}' {details}"
    except Exception as error:  # e.g. a name that this operating system doesn't allow
        result = (
            f"Saved current state {details}, but not its name '{tag}': {error}. "
            f"restore('{commit_id[:8]}') brings it back"
        )
    if left_out:
        result += f". WARNING: these variables cannot be saved: {_listed(left_out)}."
    return result


_fle_restore = version_control.restore.fn


@_replace_tool
async def restore(ref: str) -> str:
    """
    Restore to a previous tagged state or commit ID

    Args:
        ref: Tag name or commit ID (can be abbreviated)
    """
    # Without a connection FLE restores nothing and still reports success.
    try:
        instance = await _connect()
    except Exception as error:
        return f"Not restored, there is no connection to the Factorio server: {error}"
    instance.restore_report = ""
    result = await _fle_restore(_known_ref(state.get_vcs(), ref))
    if instance.restore_report:
        _record_code(state.get_vcs(), f"restore({ref!r})")
    if not _connection_ok(instance):
        return "Not restored completely, the RCON connection broke. Try again."
    return f"{result}. {instance.restore_report}" if instance.restore_report else result


_fle_view_code = version_control.view_code.fn


@_replace_tool
async def view_code(ref: str = "", limit: int = 5) -> str:
    """
    View the code that execute() ran since the last checkpoint, or the code that led to an earlier one

    Args:
        ref: Tag name or commit ID of a checkpoint. Leave it out for the code since the last one.
        limit: How many calls to show, counted back from the latest one
    """
    try:
        await _connect()
    except Exception as error:
        return f"No connection to the Factorio server: {error}"
    vcs = state.get_vcs()
    if ref:
        return _latest_calls(await _fle_view_code(_known_ref(vcs, ref)), limit)
    code = _recorded_code(vcs)
    if not code:
        return "No code ran since the last checkpoint. view_code(<tag>) shows the code that led to one."
    return _latest_calls(f"Code since the last checkpoint:\n\n```python\n{code}\n```", limit)


@_replace_tool
async def undo() -> str:
    """Disabled, because execute() does not save a checkpoint per call. Use restore() instead."""
    return (
        "undo() is disabled: there is no checkpoint per execute() call, so it would drop "
        "everything since an older commit(). Use view_history() and restore(<hash>)."
    )


RENDER_DISABLED = (
    "Rendering is disabled, because it locks up the single-threaded MCP server. "
    "Inspect the factory via get_entities(radius<=30) or RCON instead."
)


@_replace_tool
async def render(center_x: float = 0, center_y: float = 0) -> str:
    """Disabled, because headless rendering locks up the single-threaded MCP server."""
    return RENDER_DISABLED


# --- MCP resources ---------------------------------------------------------------------


@_replace_resource
async def status() -> str:
    # FLE only looked at the connection the first time, and always reported it as fine later.
    try:
        instance = await _connect()
    except Exception as error:
        return f"Not connected to the Factorio server: {error}"
    return f"Connected to the Factorio server at {instance.address}:{instance.tcp_port}"


@_replace_resource
async def metrics() -> dict:
    """What was produced (output) and used up (input) within one second of real time"""
    # FLE also read every building on the map for this, twice, and then left them out.
    read = (await _connect()).first_namespace._get_production_stats
    before = ProductionFlows.from_dict(read())
    await asyncio.sleep(1)
    return before.get_new_flows(ProductionFlows.from_dict(read())).to_dict()


# FLE reads the recipes from a file that is not in its package. The running game has them
# too, with its mods and the real amounts and times.
_READ_RECIPES = """
local recipes = {}
for name, recipe in pairs(prototypes.recipe) do
    if #recipe.ingredients > 0 and not recipe.hidden then
        recipes[name] = {
            name = name, ingredients = recipe.ingredients, results = recipe.products,
            energy_required = recipe.energy
        }
    end
end
return recipes
"""


@_replace_resource
async def prototypes() -> list[str]:
    return sorted(_lua(await _connect(), _READ_RECIPES))


@_replace_resource
async def recipe(prototype: str) -> str:
    recipes = _lua(await _connect(), _READ_RECIPES)
    if prototype not in recipes:
        similar = difflib.get_close_matches(prototype, recipes)
        hint = f" Similar names: {', '.join(similar)}." if similar else ""
        return f"There is no recipe '{prototype}'.{hint} fle://prototypes lists all of them."
    return json.dumps(recipes[prototype], indent=2)


_SCORE_MANUAL = """# score

`score()` returns the value that our factory has added since the last `restore()`, or since we connected, as a tuple `(total, automated)`.

- `total`: everything that was produced minus everything that was used up. Each item has a price that is calculated from its recipe.
- `automated`: the same without what we harvested and crafted by hand.

```python
before = score()[1]
sleep(15)
print(score()[1] - before)  # the value that our machines added meanwhile
```
"""

_fle_manuals, _fle_manual = resources.manuals.fn, resources.manual.fn


@_replace_resource
async def manuals() -> dict:
    """Get the names of all API methods. fle://api/manual/{method} explains one of them"""
    names = (await _fle_manuals())["tools"]
    return {"tools": sorted(set(names) - {"shift_entity"})}  # not available in execute()


@_replace_resource
async def manual(method: str) -> str:
    methods = (await manuals())["tools"]
    if method not in methods:
        return f"There is no method '{method}'. Available methods: {', '.join(methods)}"
    return _SCORE_MANUAL if method == "score" else await _fle_manual(method)


@_replace_resource
async def render_at(center_x: str, center_y: str, radius: str) -> str:
    """Disabled, because headless rendering locks up the single-threaded MCP server."""
    return RENDER_DISABLED


# With an output schema Claude Code gets the text as JSON, which has \n instead of line breaks.
@mcp.tool(annotations={"readOnlyHint": True}, output_schema=None)
async def read_resource(ctx: fastmcp.Context, uri: str = "") -> str:
    """
    Read an fle:// resource, such as fle://status, fle://inventory or fle://entities/{x}/{y}/{radius}

    fle://api/manual lists the API methods, and fle://api/manual/{method} explains one of them. Claude Code has a tool of its own for resources, but leaves it out of agents that run in the background.

    Args:
        uri: Address of the resource. Leave it out for a list of all resources.
    """
    if uri:
        return "\n".join(part.content for part in await ctx.read_resource(uri))
    offered = {**await mcp.get_resources(), **await mcp.get_resource_templates()}
    return "\n".join(
        f"{address}: {' '.join((resource.description or '').split())}"
        for address, resource in offered.items()
    )


# --- MCP prompts -----------------------------------------------------------------------

_load_tutorial = prompts.load_tutorial_md


def _load_tutorial_without_disabled_tools():
    """FLE's tutorial without the lines that recommend rendering, or FLE's Unix-like tools."""
    lines = _load_tutorial().splitlines()
    return "\n".join(line for line in lines if not re.search("(?i)render|unix-like|`grep`", line))


prompts.load_tutorial_md = _load_tutorial_without_disabled_tools
