# Troubleshooting

## Connection

| Symptom | Cause | Fix |
|---|---|---|
| "the server of this project is not running" | Container stopped | `docker compose up -d --wait` |
| "the docker command was not found" | Docker not installed or not on `PATH` | Install or start Docker |
| "another Claude Code window of this project is using the Factorio server" | The lock is held | `commit` in that window and close it, then `reconnect` and `restore` |
| "the Factorio server was restarted" | FLE's scripts and the world are gone | Restart the MCP server with `/mcp`, then `restore` |
| `config/rconpw is missing` | Setup not run | `uv run python setup_local.py`, then start the server |
| Server does not start, log mentions `GAME_ADDRESS` | Port opened without user verification | Turn verification on, or remove `GAME_ADDRESS` |
| MCP server times out on start | First load of FLE's scripts is slow | Keep `.claude/settings.json` timeouts |

## World and checkpoints

| Symptom | Cause | Fix |
|---|---|---|
| World empty | First connection of a session, `/mcp` restart, or container restart | `restore` the latest checkpoint |
| Labs idle, all science belts full | Research queue empty after a restore | Queue research |
| Agent cannot reach distant targets | Reach bonuses dropped | Re-apply over [RCON](Operating-Guide.md#rcon) |
| Items not flowing after restoring an old checkpoint | Underground belts unpaired or reversed | Re-pair and check the input end is upstream |
| Wrong items on belts after restoring an old checkpoint | Splitter filters lost | Re-apply [splitter settings](Factory-Layout.md#splitter-settings) |
| Remote buildings missing after restoring an old checkpoint | 500-tile limit | Rebuild; newer checkpoints cover the whole map |
| A tag restores the wrong state (old checkpoints) | Tag offset | Restore by commit ID |
| Server crashes with `Cannot serialise lua functions` | Autosave or `game.server_save` | Keep autosave at 0 and use `commit` |

## Execution

| Symptom | Cause | Fix |
|---|---|---|
| `[interrupted]` | Call ran past 60 s | Check what was placed, then split the work |
| `fle://entities` errors | More than 20 entities | Use `get_entities` in `execute` |
| `get_entity` on a lab hangs | Slow lab serialization | Verify with research progress or RCON |
| `place_entity(Lab)` raises `[processing]` | Known quirk | Check that the lab exists |
| Status looks stale (silo "preparing, 98 parts") | Stale FLE state | Query the game over RCON |
| RCON command returns nothing | Lua error, or line breaks | Fix the command; keep it on one line |

## Factory

| Symptom | Cause | Fix |
|---|---|---|
| Oil pipeline accepts no fluid, pumpjack boxes stay at 500 | Segment longer than about 300 tiles | A powered pump at least every 280 tiles |
| Underground entrance fed from the side passes one lane | Game mechanic | Feed it from behind |
| Downstream machines starve on a shared belt | Two products on one lane | Side-load with a dummy belt, or a filter splitter |
| Furnace column half idle | Single ore lane (7.5/s) | Feed both lanes and move coal off the ore belt |
| Steel stuck at 1.5/s | One yellow lane of plates | Fast belt on the input |
| `add_research` returns false | Prerequisites not researched | Queue prerequisites first |
| `oil-processing` cannot be queued | It is a trigger technology | Get a pumpjack mining crude |

## Incident catalogue from the run

| # | Symptom | Cause | Resolution |
|---|---|---|---|
| 1 | World empty after a `/mcp` or container restart | A new connection resets the world, and containers restart from old saves | Restore, then repair |
| 2 | `execute` returns only `player` after a timeout | Stale data on the socket | Scoped queries; socket replaced automatically |
| 3 | Server crash on save | FLE functions in `storage` | No autosave |
| 4 | Agent cannot reach targets | far-reach ignores scripted characters | Force bonuses |
| 5 | Belts broken after restore | Undergrounds unpaired | Patched in checkpoints |
| 6 | MCP server hangs | Placing splitters through FLE | Place over RCON |
| 7 | Wrong items after restore | Filters wiped | Patched in checkpoints |
| 8 | Pipeline stall | Segment too long | Pumps |
| 9 | Remote builds missing | 500-tile limit | Whole map saved now |
| 10 | `commit` over 600 s | Slow transfer of a large answer | Rewritten transfer |
| 11 | Tag restores wrong state | Tag offset | Patched |
| 12 | Empty world saved | Failed commit and silent re-init | `commit` refuses without a connection |
| 13 | Labs idle | Queue emptied by restore | Re-queue |
| 14 | Freeze | `render` and lab `get_entity` | Render disabled; avoid the call |
| 15 | Stale silo status | FLE cache | RCON query |
