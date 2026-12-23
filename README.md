# Playthrough Result: Rocket Launched
*(This section and the ones below were drafted by Claude from `log.md`, `TODO.md`, the checkpoint history and my own notes. The long version, with the full timeline, is in [RETROSPECTIVE.md](RETROSPECTIVE.md).)*

The run is complete: every item of `TODO.md` Phases 0-8 is checked off, and a rocket carrying a satellite was launched (`rockets_launched = 1`). The final checkpoint is the commit tag `rocket-launched`.

| What | Final state |
|---|---|
| Science | Red, green, blue, purple and yellow all at 20+ SPM (measured with free lab draw: red 36, green 30, blue 22.5, purple 25, yellow ~24) |
| Labs | 13, lab-speed research, 2x productivity-module-1 each |
| Power | 1 offshore pump : 20 boilers : 40 steam engines (36 MW) |
| Oil | 8 pumpjacks over two oil fields (the farthest ~670 tiles from the base), 3 pipeline pumps, 2 advanced + 3 basic refineries, 4 plastic plants |
| Copper | Home patch plus a second outpost ~500 tiles away (28 drills, 24 electric furnaces, ~720-belt trunk) |
| Rocket | 1 silo with 4x productivity-module-3, rocket fuel block, satellite assembled and loaded, launched |
| Timeline | Run 1 (Nov 25-26, 2026) was reset; the successful Run 2 started Dec 2 and launched Dec 6 (96 commits in the repo, most of them hook auto-saves) |
| Model | Mostly Sonnet 5.5 on medium effort, sometimes high |

![Rocket Silo!](docs/images/rocket-silo-buggedtexturelol.png)

More screenshots: [steam power](docs/images/36mw-steam-power.png), [plate smelting](docs/images/basic-plate-smelting.png), [assemblers and automation](docs/images/assemblers-and-automation.png), [oil processing](docs/images/oil-processing.png), [labs and science](docs/images/labs-and-science.png)

# How the Human and the AI Improved Together
This did not work from the first prompt, and the improvement went both ways.

**What I (the human) changed over time**
- I started by asking for whole processes ("build a smelting column, then x, then y, then z"). Those got stuck after a few minutes. Switching to one small, specific task per prompt (the micro-directives listed above) was the single biggest improvement.
- I stepped in whenever MCP issues or tool timeouts hit: patching `tools.py`, writing custom Python and Lua helper scripts, editing files by hand, and tuning the mod stack (far-reach, infinite resources, feature flags).
- I rewrote the `CLAUDE.md` that came with the cloned repo into a short, strict rulebook (68 KB down to ~7 KB), and I kept a `TODO.md` that Claude had to follow one item at a time.
- Some early runs were wiped while I was still learning to code with Claude; some problems I could not fix at the time and I started over instead of forcing it.
- Some `TODO.md` steps were not followed to the letter. That never blocked the run, and it taught me how I should have directed Claude from the start.

**What Claude changed over time**
- It kept `log.md` as a running record of coordinates, bounding boxes, bugs and lessons, and it kept a small memory of hard-won rules (splitter hangs, save crashes, restore quirks, pipeline limits).
- It moved from slow in-game API calls to planning in Python and building over RCON, with dry-run placement checks and repair scripts after restores.
- It turned recurring failures into checklists (see the lessons block at the bottom of `CLAUDE.md`) and corrected its own ratios: the as-built numbers in `TODO.md` Appendix A are what really reached 20 SPM.

# What Broke Along the Way (and the Fix)
| Problem | Fix |
|---|---|
| `/mcp` restarts, container restarts and tool timeouts wiped the world several times | `restore(<hash>)` plus a repair routine (reach bonuses, game speed, belts, oil field) |
| Underground belts came back unpaired or reversed after every restore | Re-pair over RCON and check direction, not just pairing. Checkpoints now keep which end is the exit |
| Splitters hung the MCP server; splitter filters were lost on restore | Place them over RCON; keep the list of filters/priorities and re-apply it. Checkpoints now keep both |
| Autosave / `game.server_save` crashed the server (FLE keeps functions in `storage`) | Autosave off, use FLE `commit`/`restore` |
| Pipelines over ~300 tiles stopped flowing | A powered pump at most every 280 tiles |
| Far-away builds (oil field B) silently vanished after a restore | Compare entity counts of remote builds after every restore. The cause was FLE's limit of 500 tiles around the spawn, so `fle_patches.py` now saves the whole map |
| `commit()` timed out at 4x game speed | Set speed to 1 for the commit, then back to 4. The speed was not the cause: FLE needs over 10 minutes to transfer a factory this size, `fle_patches.py` about 3 seconds |
| FLE reported a stale silo state at launch | Verify with a direct RCON query |
| Science stuck below 20 SPM | Fixed in order: labs, plastic, circuits, lane clogs, steel and rails, yellow science |

# Why This Matters as a Benchmark
I want AI agents in general to get better at modded environments and at longer, more complex tasks. This run is my first data point: a vanilla 2.0 rocket launch with a handful of mods, directed by a beginner with markdown files and small prompts. The next step is the same method on heavier modded runs (my own favorites are Krastorio 2, Pyanodons and SeaBlock), where the agent has to cope with recipes and tooling it has never seen. [RETROSPECTIVE.md](RETROSPECTIVE.md) lists what a future agent needs to be good at, based on where this run stalled.


# My Overview
## At the end you'll find the credits for the repo I cloned!
Hello! I'm jfma37, a Factorio enthusiast (completed Krastorio 2 and Pyanodons a couple times now and waiting for SeaBlock 2.1), and I began this project as a total noob at coding and AI. What I have in mind for this project is to make Claude Code play Factorio until it completes it, no Space Age DLC unfortunately, as it would break lots of things imo, and then use the data collected as a benchmark to possibly try the same method for modded runs! Everything was done mostly in Sonnet 5.5 on Medium Effort, besides sometimes switching to High Effort.

The main repo framework is not mine, as I cloned it, although I did make some substantial modifications in how it runs and works, all by trial-and-error while actually learning how to code! Surprisingly, it wasn't as difficult as I'd imagined, but I'm sure an epxperienced coder/developer would be able to optimize everything even more than I already will.

I hope this project will be able to provide with a fun insight on how AI works with lots of data at hand, managing multiple tasks and respecting a given order of events to bring to completion.

## First-time setup
You need [Docker](https://docs.docker.com/get-started/get-docker/), [uv](https://docs.astral.sh/uv/getting-started/installation/) and Claude Code. To watch the run you also need Factorio 2.0.73. Run the commands from the project folder.

1. Install the Python environment:

```shell
uv sync
```

2. Create `.mcp.json` and the server config files from their `.example` versions, with a random RCON password in `config/rconpw`. The script only creates what is missing, so it never overwrites your own settings. It also turns on a git hook that stops a commit while a text file has a byte order mark:

```shell
uv run python setup_local.py
```

3. Put your Factorio username in `config/server-whitelist.json` and `config/server-adminlist.json`. Otherwise the server won't let you in to watch, or won't let you run the camera script below.
4. Download these three mods as .zip files into `mods/` (the Mod Portal asks for a Factorio account). Take exactly these versions: the newer ones of Enable all Feature Flags and Squeak Through 2 are for Factorio 2.1. Don't skip this step, because the server also starts without the mods and doesn't complain, but then the world isn't the one `CLAUDE.md` describes.

| Mod | Version | Downloads |
|---|---|---|
| Enable all Feature Flags | 1.0.2 | [enable-all-feature-flags](https://mods.factorio.com/mod/enable-all-feature-flags/downloads) |
| Infinite Resources | 0.4.9 | [sonaxaton-infinite-resources](https://mods.factorio.com/mod/sonaxaton-infinite-resources/downloads) |
| Squeak Through 2 | 0.1.5 | [squeak-through-2](https://mods.factorio.com/mod/squeak-through-2/downloads) |

`far-reach` 2.0.2 is already in the repo, because its default settings are changed.

5. Create and start the server. The command returns once the server is ready for FLE. If you change `config/rconpw` later, run `docker compose restart`, because the server only reads the password when it starts:

```shell
docker compose up -d --wait
```

6. To watch, copy everything in `mods/` to the mods folder of your Factorio 2.0.73 client, so both sides run the same mods.

The first tool that Claude uses in a session connects to the server. That empties the world, so `restore()` a checkpoint right after it. Only one Claude Code window at a time can use the server: in a second one the tools leave the world alone and say why they don't work.

After a change to `fle_patches.py`, run its tests. They start a second, temporary server and leave your factory alone:

```shell
uv run python -m unittest discover tests
```

Don't write files of this project with `>`, `Out-File` or `Set-Content` in Windows PowerShell 5.1, the version that comes with Windows. With `-Encoding UTF8` they put a byte order mark (BOM) into the file, and without it they don't write UTF-8 at all. `.editorconfig` can't prevent that, because PowerShell doesn't read it. Use PowerShell 7 (`pwsh`), which writes UTF-8 without the mark, or this:

```powershell
[IO.File]::WriteAllText("$PWD\log.md", $text, [Text.UTF8Encoding]::new($false))
```

The git hook from step 2 and a check on every pull request reject a file that has a mark anyway, and tell you how to remove it.

If you ever edited FLE's files in `.venv` by hand, uv's cache may have the edits too and put them into every new environment. Close all Claude Code windows, because uv waits until its cache is no longer in use, then bring the original files back:

```shell
uv cache clean factorio-learning-environment
uv sync --reinstall-package factorio-learning-environment
```

### Two servers on one computer
A second copy of this project needs ports of its own. Create a file `.env` next to its `docker-compose.yml` with these lines, then run `docker compose up -d --wait`. Do this before the first checkpoint, because each RCON port has its own:

```shell
GAME_PORT=34198
RCON_PORT=27001
```

Each copy only connects to the server of its own folder. Give the folders different names, because Docker tells the servers apart by them.

### Who can join
Only this computer can reach the server, because `docker-compose.yml` opens both ports on `127.0.0.1`. Keep it like that while `require_user_verification` in `config/server-settings.json` is off, which is the default. The server then doesn't check who a player really is, and the whitelist only compares names. So anyone who reaches the game port could join under your name and run console commands as an admin.

To let others join:
1. Set `require_user_verification` to `true`. Factorio's login server then confirms every player, so everyone needs a Factorio account, and the server only starts with an internet connection.
2. Add their usernames to `config/server-whitelist.json`.
3. Add the line `GAME_ADDRESS=0.0.0.0` to the file `.env` next to `docker-compose.yml` (create it if there is none), then run `docker compose up -d --wait`.

Without step 1 the server doesn't start, and `docker compose logs` says why. Never open the RCON port 27000 to others: with its password one can do anything in the game.

## How to start-up the FLE and how I followed the AI's movements
- Start Docker Desktop & Boot the Existing Factorio Server
1. Open Docker Desktop from the Windows Start Menu and wait until the bottom-left indicator turns green (Engine running).
2. Open PowerShell, navigate to your project folder, and start the server (do not use down -v). This also creates the container if there is none yet, and updates it when `docker-compose.yml` has changed:

```shell
cd <your project folder>
docker compose up -d --wait
```

- Launch Claude Code & Restore Your Latest Checkpoint
1. In the same PowerShell window (PS <your project folder>>), start Claude Code on medium effort (or replace `medium` with `high`):

```shell
claude --model sonnet --effort medium
```

Or use this if you want to resume your previous chat history:

```shell
claude --continue --model sonnet --effort medium
```

2. Once connected (factorio-fle shows green under /mcp), paste this startup prompt so Claude reconnects and restores your saved world state:

```text
Call reconnect(), check view_history() / list_tags() to restore our latest checkpoint if the server reset on startup, verify fle://status, log.md, and TODO.md, and tell me which step in TODO.md is next.
```

- Connect the Live Factorio 2.0.73 Spectator Client (you need to download the correct version of the game from the main factorio.com website)
1. Launch `bin\x64\factorio.exe` from your Factorio 2.0.73 spectator install folder.
2. Click Multiplayer -> Connect to address, enter `127.0.0.1:34197`, and click Connect. The server only accepts connections from the computer it runs on.
3. To lock your camera onto Claude's character in real time, open chat (~ or Enter) and paste this one-line Lua tracker (press Up Arrow + Enter a second time if Factorio shows the achievement warning):

```lua
/c local me = game.player; script.on_event(defines.events.on_tick, function() if not me.valid then return end; for _, c in pairs(me.surface.find_entities_filtered{type="character"}) do if c ~= me.character then me.set_controller{type=defines.controllers.cutscene, waypoints={{position=c.position, transition_time=0, time_to_wait=1}}}; break end end end)
```

# What I learned thanks to this project
## Project Overview & Architecture
Goal: Port and optimize the Linux-oriented Factorio Learning Environment (FLE) so Claude Code (Sonnet) can autonomously play Factorio 2.0 (Vanilla + QoL mods) from tick 0 to Rocket Launch on Windows 11, complete with live spectator camera tracking, strict token/ratio guardrails, and zero-token automated GitHub documentation.

Claude Code CLI (Sonnet):
- Memory & Guardrails: CLAUDE.md, TODO.md, log.md, pro_ratios.md
- Execution Strategy: Single-Objective Micro-Directives + Zone Map

> stdio (JSON-RPC)

run_mcp.py (Stream-Isolated FastMCP Bridge)
- Python 3.12 (.venv) | Stock FLE + fle_patches.py (~2s execution latency)
- Exposes Live Game & Checkpoint Tools (execute, commit, restore, etc.)

> TCP RCON (Port 27000)

Docker Headless Factorio 2.0.73 Server
- 4 vCPUs / 8 GB RAM | Custom Seed (44340) | Peaceful Mode
- 40+ Injected Lua Agent/Admin Control Scripts

> UDP Multiplayer (Port 34197)

Live Factorio 2.0.73 Spectator Client
- Whitelisted Localhost Connection + Tick-Synced Camera Lock

## Cross-Platform Environment & Python Dependency Resolution
- Challenge: The upstream factorio-learning-environment (FLE) repository assumed a Linux environment (run-envs.sh, Unix shell scripts, python3 symlinks) and defaulted to Python 3.14 on Windows, triggering dependency conflicts across fastmcp, mcp, pydocket, a2a-sdk, and dulwich.
- Steps & Fixes:
	1. Isolated Python 3.12 Environment: Initialized a dedicated uv virtual environment (`.venv` in the project folder) pinned to Python 3.12 (requires-python = ">=3.12").
	2. Transitive Dependency Pinning: Resolved incompatibilities by pinning fastmcp==2.12.4, pydocket<0.17 (avoiding breaking PrivateKeyJWTClientAuthenticator changes in 0.32+), mcp==1.16.0, and dulwich.
	3. Library Patching: Stripped deprecated dependencies=["dulwich", "numpy", "pillow"] kwargs from FastMCP(...) so the MCP server registered cleanly. This patch and the ones to FLE's MCP tools described below live in fle_patches.py, which run_mcp.py loads at startup, so `uv sync` on a fresh clone is enough and nothing inside `.venv` is edited by hand.

## Solving MCP stdio Protocol Pollution & Startup Timeouts
- Challenge 1 (stdio JSON-RPC Handshake Corruption): During import, FLE printed legacy Gym deprecation banners and 27000: Loading action... RCON logs directly to stdout, breaking Claude Code's stdio JSON-RPC handshake.
  	- Fix: Built a custom launcher (run_mcp.py) that sends everything FLE prints to stderr for the whole session, so only JSON-RPC messages reach stdout. The first version only covered the imports, and a print during a later tool call could still swallow a reply.
- Challenge 2 (Cold-Boot Startup Timeout): Loading FLE's Lua control scripts into the live Factorio server took ~43 seconds against Claude Code's default 30-second startup ceiling (CONNECT_TIMEOUT).
	- Fix: Configured "MCP_TIMEOUT": "1800000" (30 minutes) and "MCP_TOOL_TIMEOUT": "1800000" in .claude/settings.json.
- Challenge 3 (Server Reset on /mcp Restart): Discovered via state.py inspection that FLE's startup/shutdown lifecycle calls reset() on the live server whenever /mcp restarts.
	- Fix: Established a mandatory /mcp reconnect + restore(<commit_hash>) (or coordinate-blueprint rebuild) recovery protocol after any MCP session restart.
  
## Containerized Factorio 2.0.73 Server, AI Mod Tuning & Live Spectating
- Server Configuration: Deployed factoriotools/factorio:2.0.73 via docker-compose.yml (stripping space-age, elevated-rails, and quality for pure Vanilla 2.0), using deterministic world generation (--map-gen-seed 44340), disabled enemies/pollution/cliffs (peaceful_mode: true), "auto_pause": false, and container limits of 4 vCPUs / 8 GB RAM.
- Synced Mod Stack & Custom AI Reach Tuning: Configured identical mod-list.json and mod archives across both the Docker server and standalone 2.0.73 spectator client:
  	- enable-all-feature-flags: Unlocks Vanilla 4-high belt stacking (60 items/s on yellow belts) and Fluid System 2.0.
	- sonaxaton-infinite-resources: Eliminates ore and oil well depletion so the agent focuses on expansion rather than outpost teardown.
	- squeak-through-2: Shrinks entity hitboxes to prevent character pathing collisions in dense builds.
	- far-reach (Custom AI Tuning): Modified mods/far-reach/settings.lua (default_value = 5000 for build, reach, and resource-reach; 1000 for item-drop; 0 for item-pickup to prevent belt-vacuum inventory clogs) and deleted cached mods/mod-settings.dat so Factorio regenerated clean AI reach defaults.
- Live Spectating: Configured config/server-whitelist.json on localhost:34197 with an on_tick Lua camera-tracking script to follow Claude's character in real time.

## Eliminating execute() Latency & RCON Desyncs (fle_patches.py)
- Challenge 1 (120-Second Per-Call Bottleneck): As the factory grew into Phase 4+, every execute() call began taking >120 seconds because FLE serialized the full GameState, ran a pure-Python dulwich Git commit (vcs.commit(...)), wrote state dumps to /tmp/factorio_game_state.json, and sent 3 extra RCON round-trips (teleport, kill_all_units, rendering.clear()) after every call.
	- Fix: Replaced FLE's execute() tool in fle_patches.py to bypass per-call GameState serialization ([fast-exec]) and strip all post-call RCON/JSON dumps, dropping execute() latency from 120+ seconds down to ~1–2 seconds.
- Challenge 2 (RCON Socket Poisoning on Timeout): Unscoped get_entities() calls (dumping 800+ entities) or get_entity() calls touching Labs exceeded the 60s timeout, leaving stale output on the TCP socket so subsequent execute() calls returned bare "player", while @mcp.tool() reconnect() was merely a no-op stub.
  	- Fix:
		1. Wrapped ns.get_entities to enforce a safe default radius=30 when omitted.
		2. Made @mcp.tool() reconnect() open a new RCON connection. FLE's own instance.reconnect() does nothing while the old socket is still open, which is the state a timeout leaves behind.
		3. execute() now stops code that runs longer than 60 seconds and opens a new RCON connection before it answers. Otherwise the old code keeps building in the background and its replies end up in later calls.
		4. commit() and restore() refuse to run without a working connection. FLE's versions report success and save or load an empty world.
- Challenge 3 (Slow A Pathfinding & Underground Belt Quirks):* Injected place_line(), place_poles(), and place_underground_pair() directly into the FLE execution namespace to place straight belt/pipe runs, evenly spaced power grids, and paired underground exits in single fast loops.
- Challenge 4 (Incomplete and Slow Checkpoints): FLE's commit() and restore() only covered 500 tiles around the spawn, which is why oil field B vanished after every restore, and one entity that the game can't create (such as a ghost) stopped a restore halfway. Underground exits, filters, splitter priorities, modules, fluids, chest limits and the contents of assembling machines, logistic chests and roboports were lost as well. A commit of the finished factory also took over 10 minutes, because FLE's RCON client needs time that grows with the square of an answer's length.
	- Fix: commit() saves every building on the map, with its settings, in a compressed transfer (about 3 seconds for the finished factory). restore() first generates the land under far-away buildings, then reports how many came back and lists the ones that didn't.
- Challenge 5 (Silent Typos): FLE skipped a call to a function that doesn't exist when it stood on its own line, so a script with `place_entitty(...)` could still print "3 furnaces placed".
	- Fix: execute() stops at that line with a NameError and suggests similar names.
- Challenge 6 (Missing Recipe File): fle://recipe/{name} and fle://prototypes always failed, because FLE 0.4.3 looks for a recipes.jsonl that is not in its package.
	- Fix: Both read the recipes from the running game, so they also match its mods.
- Challenge 7 (False "Failed to connect"): The first fle://status of every session reported a failure on a working connection, because FLE loaded that same missing recipe file while it connected. Every later one said "Connected" without looking.
	- Fix: Connecting no longer depends on the recipes, and fle://status checks the connection each time and gives the reason when there is none.
- Challenge 8 (Background Agents Without Manuals): Claude Code starts agents in the background by default and leaves its ReadMcpResourceTool out there, so our agents could not read any fle:// resource, including FLE's manuals.
	- Fix: The MCP server offers the same resources through a tool of its own, read_resource(). Claude Code keeps MCP tools in background agents.
- Challenge 9 (Rendering Freezes the Server): Headless rendering locks up the single-threaded MCP server. render() was already disabled, but the same picture was still available as the resource fle://render/{x}/{y}/{radius}.
	- Fix: Both answer with a message that says why they are disabled and what to use instead.
- Challenge 10 (view_code Always Empty): FLE kept the code of every execute() call in the checkpoint it made for that call. Without those slow checkpoints, view_code only answered "No code found".
	- Fix: execute() adds its code to a file next to the checkpoints, and commit() moves it into the new checkpoint. view_code() without a tag shows what ran since the last checkpoint, even after a crash.
- Challenge 11 (Variables Turned into None): After a restore(), most variables from earlier execute() calls were None and code went on with that. FLE saves them with the checkpoint, but its check of what can be saved turns down numbers, text, lists, dicts and buildings that place_entity() returned. And with a namedtuple among the variables, commit() saved nothing at all.
	- Fix: commit() saves them all. A variable that is not in the checkpoint is undefined after restore(), so using it stops the code, and the answer of restore() names it.
- Challenge 12 (Old Values Come Back): In execute(), `x, y = 5, 6` was undone without an error when x and y already existed. The same happened to swaps, loop variables, `del x`, and to what a function changed with `global` in a line like `n = bump()`. After every statement FLE puts back the variables it has stored, but it only stored what a plain `x = 5` changes. And after an error it went back to even older values, although the buildings placed until then stayed.
	- Fix: execute() stores every change, and functions use the same variables as the code that calls them, like in plain Python.
- Challenge 14 (continue That Doesn't Skip): In execute(), a `continue` or `break` inside an `if` or `try` only took effect after the rest of the loop body had run once more. So `if occupied(spot): continue` still placed the building on that spot. FLE takes loops, conditions and functions apart and runs the pieces itself, which also broke `break` in the `else` of an inner loop, decorators and functions that return functions. And `exit()` cut the connection to Claude Code.
	- Fix: Python runs the code now. execute() only keeps what FLE adds on purpose: names of FLE can't be redefined, `return` ends the code, and `print()` shows the line it is on.
- Challenge 13 (Underground Belts Break get_entities()): The call failed, with only a number as the reason, when the two ends of an underground belt were more than 4 tiles apart or one of them was outside the scanned area. It also left out a belt that only had items on the right lane of its entrance, without an error. connect_entities() failed in the same way on a line with an underground belt.
	- Fix: The ends are matched by the connection the game reports instead of a search within 4 tiles, and every belt is in the answer with the right number of items.
- Challenge 15 (Long Answers Take a Minute): In the finished factory get_entities() took almost 60 seconds with its default radius, and fle://metrics over 100. FLE's RCON client goes through an answer byte by byte, in a time that grows with the square of its length, and fle://metrics also read every building on the map just to leave them out.
	- Fix: Answers are read by the length they start with, and fle://metrics only asks for the production statistics. Both take 1 to 3 seconds now.
- Challenge 16 (A Second Window Empties the World): FLE connected as soon as Claude Code started, which resets the world. So a second window in the same project deleted what the first one was building, without a warning.
	- Fix: Only the first tool call connects, and only one MCP server per project can. The others say which process is using the server.
- Challenge 17 (Two Factorio Servers on One Computer): FLE connected to every container with "factorio_" in its name and used the one with the lowest port. With a second project the MCP server didn't start, or both worlds were emptied if they had the same password.
	- Fix: The MCP server asks Docker Compose for the port of its own server, and the container's name no longer matches what other projects with FLE look for.
- Challenge 18 (Checkpoints Without a Name): With a space or a colon in the name, commit() failed after saving, so the checkpoint could only be restored by its hash.
	- Fix: Characters that Git or Windows don't allow in a name become dashes, and restore() also finds the checkpoint by the original name.
- Challenge 19 (Nothing Works After Starting From a Save): When the newest file in saves/ was made while FLE had been in use, commit() and place_entity() failed with "attempt to call a nil value" after a server restart. A save can't hold FLE's functions, but it does hold the list of scripts that FLE had loaded, so FLE skipped them.
	- Fix: When the game has none of FLE's functions, that list is dropped and FLE loads everything again.

## 4x Engine Simulation Speed & Save Crash Resolution
- 4x Simulation Speed (game.speed = 4): Added a script.on_nth_tick(1, ...) hook in scenarios/open_world/control.lua (and applied via RCON) running the headless server at 240 UPS (4x speed), cutting smelting, belt saturation, and research wait times by 75%.
- Factorio 2.0 on_save() Crash Diagnosis: Discovered that enabling autosave_interval or invoking game.server_save / /server-save while FLE is connected crashes Factorio 2.0 with Cannot serialise lua functions because FLE stores live Lua callbacks inside Factorio's global storage table.
  	- Fix: Kept "autosave_interval": 0 in config/server-settings.json, avoided mutating storage, and relied on FLE's in-memory VCS checkpoints (commit / restore) paired with exact coordinate persistence in log.md.

## Prompt, Ratio & Spatial Engineering (CLAUDE.md, TODO.md, pro_ratios.md)
- 90% Prompt Compression: Trimmed CLAUDE.md from 68 KB (~17,000 tokens) down to ~7 KB, stripping verbose tutorial boilerplate and full-manual dumps (~15,000 tokens saved per turn) in favor of on-demand fle://api/manual/{method} lookups.
- Ratio & Workaround Standardization: Encoded exact 20 SPM Vanilla 2.0 ratios in references/pro_ratios.md (1:10:20 steam power, 24-furnace columns, 3:2 green circuits, 4:1:4 advanced oil cracking, 4x productivity-module-3 Rocket Silo) and documented FLE API workarounds (Lab get_entity avoidance, integer centers for 2x2 furnaces, nearest(Resource.Wood) for tree clearing).
- Micro-Directive & Spatial Zoning Protocol: Enforced Title-Only TODO.md execution (complete one numbered module, log bounding boxes and (x, y) endpoints in log.md, mark [x], and hard-stop) with pre-flight get_entities collision checks, >= 6-tile zone buffers, and a dedicated Main Bus corridor.
  
## Zero-Token Automated GitHub Documentation (Stop Hook)
- Automated Portfolio Sync: Built a cross-platform Python Stop hook (.claude/hooks/auto_push.py). Whenever Claude finishes a turn, the hook detects changes in log.md, TODO.md, notes/, bugs/, references/, or CLAUDE.md and automatically commits and pushes them to GitHub (jfma37/autonomous-factorio-mcp-agent) at zero LLM token cost.
- Off by default: The hook only runs for people who turn it on. Copy `.claude/settings.local.json.example` to `.claude/settings.local.json`, or add its `hooks` block to the one you already have. It then works only while `main` is checked out, commits nothing but the files above, and shows a message when a push fails instead of rebasing by itself. Note that it pushes `main` as it is, including your own unpushed commits.

# Additional Gameplay Loop Information
While initializing the project, I thought to myself, "Why shouldn't I style a list to feed into the AI so that I can just oversee its work instead of manually accepting everything?" And so I wrote this, although sometimes (mostly in the early game) the AI still required me to intervene to either fix or redirect it towards a more specific goal, such as adjusting throughput or focusing on optimizing infra before moving on to another phase. Anyways, here are the main prompts the AI has followed. I sadly can't include those prompted by me in the terminal as they were thought on the spot, and I didn't consider writing them down for you all to see. Apologies for that.

## Gameplay Phases
### Phase 0: Terrain Survey & Zone Allocation
- Initialize per CLAUDE.md, then execute 0.1 Resource & Water Scan and stop.
- Execute 0.2 Factory Zone Reservation from TODO.md and stop.

### Phase 1: Bootstrap Burner Loop
- Execute 1.1 Self-Fueling Coal Loop from TODO.md and stop.
- Execute 1.2 Starter Iron, Copper & Stone from TODO.md and stop.

### Phase 2: Steam Power & First Research
- Execute 2.1 1:10:20 Steam Power Plant (18 MW) from TODO.md and stop.
- Execute 2.2 Power Grid Backbone from TODO.md and stop.
- Execute 2.3 Starter Research Lab from TODO.md and stop.

### Phase 3: Electric Mining & 24-Furnace Smelting Columns
- Execute 3.1 Iron Mining & Smelting (15 plates/s) from TODO.md and stop.
- Execute 3.2 Copper Mining & Smelting (15 plates/s) from TODO.md and stop.
- Execute 3.3 Main Bus Trunk from TODO.md and stop.

### 20 SPM Red & Green Science + Starter Mall
- Execute 4.1 Automated Red Science (20 SPM) from TODO.md and stop.
- Execute 4.2 Automated Green Science (20 SPM) from TODO.md and stop.
- Execute 4.3 Capped Starter Mall from TODO.md and stop.
- Execute 4.4 Core Mid-Game Research from TODO.md and stop.

### Steel Smelting, Furnace Upgrades & Core Circuits
- Execute 5.1 Steel Smelting Line (2.8 steel/s) from TODO.md and stop.
- Execute 5.2 Steel Furnace Upgrade from TODO.md and stop.
- Execute 5.3 Green Circuit Block (6.0/s) from TODO.md and stop.

### Oil Refining, Red Circuits & Blue Science (20 SPM)
- Execute 6.1 Crude Oil Extraction from TODO.md and stop.
- Execute 6.2 Advanced Oil & Sulfur Plant (4 : 1 : 4) from TODO.md and stop.
- Execute 6.3 Red Circuit Block (1.75/s) from TODO.md and stop.
- Execute 6.4 Automated Blue Science (20 SPM) from TODO.md and stop.
- Execute 6.5 Late-Game Research from TODO.md and stop.

### Power Expansion & Purple / Yellow Science (20 SPM)
- Execute 7.1 Double Steam Power to 1:20:40 (36 MW) from TODO.md and stop.
- Execute 7.2 Stone Brick Line from TODO.md and stop.
- Execute 7.3 Automated Purple Science (20 SPM) from TODO.md and stop.
- Execute 7.4 Blue Circuits & Batteries from TODO.md and stop.
- Execute 7.5 Automated Yellow Science (20 SPM) from TODO.md and stop.
- Execute 7.6 Lab Productivity Boost from TODO.md and stop.

### Rocket Silo & Launch
- Execute 8.1 Rocket Fuel & Dedicated Rocket Parts from TODO.md and stop.
- Execute 8.2 Rocket Silo & Productivity Modules from TODO.md and stop.
- Execute 8.3 Satellite Assembly from TODO.md and stop.
- Execute 8.4 Launch Rocket from TODO.md and stop.

# Key Takeaways & Skills Demonstrated

- AI Agent & MCP Architecture: Designing reliable tool-use loops, stdio JSON-RPC stream isolation, and externalized markdown memory systems for long-horizon autonomous tasks.
- Systems & DevOps Engineering: Docker resource tuning, RCON/Lua IPC debugging, dependency resolution with uv, and event-driven Git automation.
- Prompt & Constraint Engineering: Translating domain-specific math (belt throughput, machine ratios, 2D spatial zoning) into deterministic guardrails that keep LLM execution fast, accurate, and token-efficient.

# Credits
This project started as a clone of [claude-code-plays-factorio](https://github.com/JackHopkins/claude-code-plays-factorio) by Jack Hopkins, and it runs on his [Factorio Learning Environment](https://github.com/JackHopkins/factorio-learning-environment) (FLE). To install this project, follow [First-time setup](#first-time-setup) and not the steps in those two repositories: they start a different server, without these mods and patches.
