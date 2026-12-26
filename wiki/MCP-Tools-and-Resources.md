# MCP Tools and Resources

The server is registered as `factorio-fle`. It is FLE's MCP server with the changes from [`fle_patches.py`](FLE-Patches.md).

## Tools

| Tool | Arguments | What it does |
|---|---|---|
| `execute` | `code` | Runs Python against the game. Does not save |
| `reconnect` | none | Opens a new RCON connection. Only the first connection of a session empties the world |
| `commit` | `tag_name`, `message?` | Saves a [checkpoint](Checkpoints.md) |
| `restore` | `ref` | Loads a checkpoint by tag, original name or commit ID |
| `view_history` | `limit` (10) | Lists checkpoints with short IDs, tags and messages |
| `list_tags` | none | Lists named checkpoints |
| `view_code` | `ref?`, `limit` (5) | Shows recorded `execute` code since the last checkpoint, or the code that led to one |
| `read_resource` | `uri?` | Reads any `fle://` resource. Without a `uri`, lists them |
| `undo` | none | **Disabled.** There is no checkpoint per call to undo to |
| `render` | `center_x`, `center_y` | **Disabled.** Headless rendering freezes the server |

`view_history` and `list_tags` answer "No active Factorio server connection" until something else has connected, for example reading `fle://status`.

FLE's Unix-like helper tools (`ls`, `cat`, `find`, `grep`, `which`, `head`, `tail`, `tree`, `man`, `whereis`) are switched off in FLE itself.

### Answers from `execute`

| Prefix | Meaning |
|---|---|
| `[fast-exec] - stdio:` | The code ran. Printed lines follow, prefixed with their line number |
| `[interrupted]` | Stopped after 60 seconds, or the connection broke. **Part of the code may have run.** Check before retrying |
| `[not run]` | No connection to the server |

### Why there is `read_resource`

Claude Code leaves its built-in `ReadMcpResourceTool` out of agents running in the background, and that is the default. MCP tools stay available, so the same resources are also offered as a tool.

## Resources

| URI | Returns |
|---|---|
| `fle://status` | Checks the connection every time and reports address and port, or the reason it failed |
| `fle://inventory` | The character's inventory |
| `fle://position` | The character's position |
| `fle://entities/{x}/{y}/{radius}` | Entities in the area. **Errors above 20 entities**; use `get_entities` in `execute` instead |
| `fle://metrics` | Items produced and consumed during one second of real time |
| `fle://warnings` | Recent in-game alerts |
| `fle://prototypes` | Recipe names, read from the running game |
| `fle://recipe/{name}` | Ingredients, results and crafting time, read from the running game. Suggests similar names |
| `fle://api/schema` | The full API object model |
| `fle://api/manual` | Names of the API methods |
| `fle://api/manual/{method}` | Manual for one method |
| `fle://render/{x}/{y}/{radius}` | **Disabled** |

## Prompts

| Prompt | Status |
|---|---|
| `tutorial` | FLE's tutorial, with lines that recommend disabled tools removed |
| `throughput-task` | FLE's prompt. It calls a method that FLE 0.4.3 does not have, so it fails. Not patched |

## Practical rules

- Query small areas. `CLAUDE.md` caps the radius at 40 for resource queries and 30 for `get_entities`.
- Read one manual when you first use a method, never all of them.
- Do not send further MCP calls while a slow `commit` is still finishing.
