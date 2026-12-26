# FLE Patches

[`fle_patches.py`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/fle_patches.py) changes FLE 0.4.3 at runtime, so `uv sync` on a fresh clone is enough and nothing inside `.venv` is edited by hand. The patches rely on FLE internals, which is why the version is pinned. **Go through this file again before raising it.**

[`run_mcp.py`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/run_mcp.py) imports the patched server and runs it over stdio.

## Protocol safety (`run_mcp.py`)

| Problem | Fix |
|---|---|
| FLE prints status lines at any moment; one in the middle of the JSON-RPC stream swallows a reply | `sys.stdout` is replaced for the whole session: `print` goes to stderr, only the MCP transport writes to the real stdout |
| Library deprecation warnings | `warnings.showwarning` is silenced |

## Performance

| Problem | Fix |
|---|---|
| `execute` took over 2 minutes on a large factory: FLE saved, committed and dumped the whole world after every call | `execute` only runs the code |
| FLE's RCON client parses an answer byte by byte, in quadratic time. `get_entities` took almost 60 s, `fle://metrics` over 100 s | Answers are read by their length prefix |
| `fle://metrics` also read every building and then discarded them | It asks only for production statistics |
| Unscoped `get_entities` scanned 1000 tiles | Default radius 30 |

## Correctness of `get_entities`

| Problem | Fix |
|---|---|
| The call never returned next to a splitter carrying items (it grew the list it was looping over) | Lane inventories ignore the in-place add |
| It failed with a bare number when underground belt ends were more than 4 tiles apart or one was outside the area | Ends are matched through the connection the game reports |
| A belt with items only on the right lane of the entrance was left out, and the exit's right lane counted twice | Belt joining rewritten |
| The manual's `prototype=` keyword was unknown | Accepted |

## Running code

| Problem | Fix |
|---|---|
| A call to a misspelled function on its own line was skipped | Python runs the code, so `NameError` stops it |
| `x, y = 5, 6`, swaps, loop variables, `del` and `global` changes were silently undone | Every change to a variable is stored |
| `break` and `continue` inside `if` or `try` ran the rest of the loop body first | Fixed by running real Python |
| `exit()` cut the connection to Claude Code | It only ends the script |
| Timed-out code kept building in the background and its replies landed in later calls | The thread is stopped and the socket replaced |
| An empty variable list after `restore`, or a namedtuple making `commit` save nothing | Own variable packing; missing ones are undefined and reported |

## Checkpoints

| Problem | Fix |
|---|---|
| Only 500 tiles around the spawn were saved, so a distant oil field vanished | The whole map is saved |
| One entity the game could not create stopped a restore halfway | Ghosts and the like are left out |
| Exits, filters, priorities, modules, fluids and chest limits were lost | Saved and re-applied |
| A commit took over 10 minutes | Compressed, batched transfer in about 3 seconds |
| A tag pointed one checkpoint too early | The tag is set on the new commit |
| Spaces or colons in a name broke the tag after saving | Names are cleaned |
| `view_code` was always empty without per-call commits | Code is recorded to a file and moved into the next checkpoint |
| Restoring logged an error about restoring files | Disabled, since only code is stored |

## Connection and server handling

| Problem | Fix |
|---|---|
| FLE connected as Claude Code started, emptying the world; a second window wiped the first | Connect on first use, one server per project (file lock) |
| `reconnect` did nothing while the old socket was still open | Always opens a new socket, and checks FLE's scripts are still there |
| FLE's RCON password is hard-coded | Read from `config/rconpw` |
| FLE used every container with `factorio_` in its name | Asks Docker Compose for this project's own port |
| After the server loaded a save, `commit` and `place_entity` failed with `attempt to call a nil value` | FLE's stored script list is dropped when its functions are missing, so it loads them again |
| `commit` and `restore` reported success without a connection and saved or loaded an empty world | They refuse to run |
| The first `fle://status` reported failure on a good connection, later ones never checked | Checked every time |

## Missing data and unusable features

| Problem | Fix |
|---|---|
| FLE 0.4.3 looks for a `recipes.jsonl` that its package lacks | Recipes are read from the running game |
| Headless rendering froze the server, also through `fle://render` | Both disabled with an explanation |
| The manual list offered `shift_entity`; `score` had no manual | List corrected, `score` manual added |
| Background agents cannot read MCP resources | `read_resource` tool |
| FastMCP deprecation: `dependencies=` keyword | Dropped at import |
| The tutorial prompt recommended disabled tools | Those lines are removed |

## Added features

- `place_line`, `place_poles`, `place_underground_pair`, see [Python API](Python-API.md#batch-helpers-added-by-this-repository).
