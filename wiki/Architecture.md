# Architecture

## Components

```mermaid
flowchart TD
    H["Human operator"] -->|prompts| CC["Claude Code"]
    CC <-->|reads and writes| MEM["CLAUDE.md, TODO.md, log.md, references/"]
    CC <-->|"stdio, JSON-RPC (MCP)"| MCP["run_mcp.py + fle_patches.py<br/>FLE 0.4.3 MCP server, Python 3.12"]
    MCP <-->|"RCON, TCP 127.0.0.1:27000"| SRV["Headless Factorio 2.0.73 in Docker"]
    MCP <-->|dulwich Git repo| CKPT[".claude-code/ checkpoints"]
    SRV -->|"UDP 127.0.0.1:34197"| SPEC["Spectator client (optional)"]
    CC -->|Stop hook, opt-in| GH["GitHub"]
```

| Component | Role | Files |
|---|---|---|
| Claude Code | The agent. Plans, writes Python, reads state, keeps the log | `CLAUDE.md`, `.claude/` |
| Launcher | Starts FLE's MCP server and keeps stray output off the protocol stream | [`run_mcp.py`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/run_mcp.py) |
| Patch layer | Replaces or fixes parts of FLE at runtime | [`fle_patches.py`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/fle_patches.py), see [FLE Patches](FLE-Patches.md) |
| FLE | Lua scripts in the game plus a Python API for a scripted character | the `factorio-learning-environment==0.4.3` package |
| Factorio server | The game, in the container `<project folder>-server` | `docker-compose.yml`, `config/`, `mods/`, `scenarios/` |
| Checkpoint store | Saved game states | `.claude-code/` (local, not in Git) |

## How one action travels

1. Claude calls the MCP tool `execute` with a Python script.
2. The server connects if this is the first tool call of the session, then checks the RCON socket.
3. The script is appended to the code history file and run in FLE's namespace, in a separate thread with a 60-second limit.
4. Each API call (for example `place_entity`) sends a Lua command over RCON. The Lua function acts on the agent's character in the game.
5. Whatever the script printed comes back as `[fast-exec] - stdio: ...`.

Nothing is saved as a side effect. Saving is an explicit `commit`.

## Connection lifecycle

| Moment | What happens |
|---|---|
| Claude Code starts | The MCP server process starts. It does **not** connect yet |
| First tool or resource that needs the game | The server takes the project lock, finds its own container's RCON port with `docker compose port`, and creates a FLE instance. **This empties the world.** |
| Later calls | The socket is checked and reopened if needed, without resetting anything |
| A call times out or the socket breaks | The code is stopped and a new RCON connection is opened |
| A second Claude Code window | Its tools refuse to connect and name the process that holds the lock |
| Server container restarted | FLE's scripts and the world are gone. Restart the MCP server with `/mcp`, then `restore` |

After the first connection the world holds only the agent's character with 1 stone furnace, 1 burner mining drill, 5 wood and 8 iron plates, and all research is reset (the automation science pack technology is pre-researched by FLE). The game runs at speed 10, which FLE sets when it connects.

## Memory between sessions

Claude does not remember earlier sessions. Continuity comes from files:

| File | Holds |
|---|---|
| `CLAUDE.md` | Standing rules, API quirks, post-restore checklist |
| `TODO.md` | The task list, ticked item by item, plus as-built ratios |
| `log.md` | Zones, coordinates, measurements, incidents |
| `references/pro_ratios.md` | Planned production ratios |
| Checkpoints | The game world and the script's variables |

## Three limits that shaped the design

- **A narrow pipe.** The agent only sees the game through tool output, so output is kept small and queries are scoped.
- **No saves through Factorio.** FLE keeps Lua functions in the game's `storage`, so `game.server_save` and autosave crash the server. Checkpoints are done by FLE's own mechanism, rewritten in this repository.
- **Single thread.** A slow call blocks the MCP server, which is why rendering is disabled and long calls are cut off.
