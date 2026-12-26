# Server and Configuration

## Docker Compose

[`docker-compose.yml`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/docker-compose.yml) defines one service, `factorio_0`.

| Setting | Value |
|---|---|
| Image | `factoriotools/factorio:2.0.73` |
| Container name | `${COMPOSE_PROJECT_NAME}-server` (deliberately without `factorio_`, so other FLE projects do not find it) |
| Platform | `${DOCKER_PLATFORM:-linux/amd64}` |
| User | `factorio` |
| Limits | 4 CPUs, 8192 MB |
| Restart | `unless-stopped` |
| Health check | RCON port 27015 is listening (checked through `/proc/net/tcp`, so the server log stays quiet) |

### What the start script does

1. Deletes the `elevated-rails`, `quality` and `space-age` data folders, leaving vanilla 2.0.
2. If `saves/` contains a `.zip`, loads the **latest save**. Otherwise starts the `open_world` scenario with map seed **44340**.
3. Refuses to start if `GAME_ADDRESS` is not `127.0.0.1` while `require_user_verification` is not `true`.
4. Reads the RCON password from `config/rconpw`, keeping only printable characters so that a line break or BOM does not change it.
5. Starts Factorio with the settings, ban list, whitelist, admin list and mod folder from the mounted directories.

### Ports

| Purpose | In the container | On the host |
|---|---|---|
| Game | 34197/udp | `${GAME_ADDRESS:-127.0.0.1}:${GAME_PORT:-34197}` |
| RCON | 27015/tcp | `127.0.0.1:${RCON_PORT:-27000}` |

### Volumes

| Host | Container |
|---|---|
| `./scenarios` | `/opt/factorio/scenarios` |
| `./config` | `/opt/factorio/config` |
| `./mods` | `/opt/factorio/mods` |
| `./saves` | `/factorio/saves` |
| `./.fle/data/_screenshots` | `/opt/factorio/script-output` |

### `.env` variables

| Variable | Default | Effect |
|---|---|---|
| `GAME_PORT` | 34197 | Host port for players |
| `RCON_PORT` | 27000 | Host port for RCON; checkpoints are stored per port |
| `GAME_ADDRESS` | 127.0.0.1 | Set to `0.0.0.0` only with user verification on |
| `DOCKER_PLATFORM` | linux/amd64 | Container platform |

## Configuration files

Files ending in `.example` are templates. `setup_local.py` copies them to the real names, which are ignored by Git.

| File | In Git | Purpose |
|---|---|---|
| `config/server-settings.json` | template only | Server behaviour |
| `config/rconpw` | template only | RCON password (random after setup) |
| `config/server-whitelist.json` | template only | Who may join |
| `config/server-adminlist.json` | template only | Who is admin |
| `config/server-banlist.json` | template only | Banned players (empty) |
| `config/map-gen-settings.json` | yes | Terrain and resources |
| `config/map-settings.json` | yes | Game rules |
| `config/config.ini` | yes | Factorio engine configuration file |
| `.mcp.json` | template only | Registers the MCP server |

### Server settings that matter

| Key | Value | Why |
|---|---|---|
| `autosave_interval` | 0 | Autosave crashes a server FLE has used |
| `auto_pause` | false | The game must run with no players connected |
| `require_user_verification` | false | Safe only while the game port is local |
| `visibility.public` / `lan` | false | Not advertised |
| `allow_commands` | `admins-only` | Console commands |
| `afk_autokick_interval` | 0 | Spectators are not kicked |

### Map generation and rules

- `peaceful_mode: true`, enemy bases set to zero, cliff richness 0.
- Water, trees and all resources at default frequency, size and richness; infinite map size.
- Seed comes from the command line (44340), only when there is no save to load.
- Pollution, enemy evolution and enemy expansion are disabled. Technology price multiplier is 1.

## Mods

[`mods/mod-list.json`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/mods/mod-list.json) enables `base` and these four:

| Mod | Version | Effect on the run |
|---|---|---|
| `enable-all-feature-flags` | 1.0.2 | Belt stacking up to 4 high with stack inserters, and Fluid System 2.0 |
| `sonaxaton-infinite-resources` | 0.4.9 | Ore and oil never run out |
| `squeak-through-2` | 0.1.5 | Smaller collision boxes, so the character can walk between buildings |
| `far-reach` | 2.0.2 (bundled, modified) | Long build and reach distance |

### far-reach defaults in this repository

| Setting | Default here |
|---|---|
| Build, reach, resource reach bonus | 5000 |
| Item drop bonus | 1000 |
| Item pickup bonus | 0 (stops the character collecting items off belts) |

The mod applies its bonuses to **players**. FLE's agent is a script-created character, so it does not get them. The bonuses have to be set on the force over RCON after every server restart and restore. See [Operating Guide](Operating-Guide.md#rcon).

If you change the defaults, delete `mods/mod-settings.dat` so Factorio regenerates it.

## Scenarios

| Folder | Used | Content |
|---|---|---|
| `scenarios/open_world/` | yes | Sets `game.speed = 4` once, on the first tick. FLE later sets 10 when it connects |
| `scenarios/default_lab_scenario/` | no (not loaded by the compose file) | A freeplay-derived scenario carried over from the starting project |

## Claude Code settings

| File | Content |
|---|---|
| `.claude/settings.json` | `MCP_TIMEOUT` and `MCP_TOOL_TIMEOUT` set to 1800000 ms (30 minutes). Loading FLE's scripts took about 43 s, past the 30 s default |
| `.claude/settings.local.json.example` | The optional [auto-push hook](Operating-Guide.md#optional-auto-push-of-progress-notes) |
| `.claude/agents/` | Four subagent definitions, see [Agent Rules and Method](Agent-Rules-and-Method.md#subagents) |
| `.mcp.json.example` | Server `factorio-fle`, started with `uv run python run_mcp.py` |

## Python dependencies

[`pyproject.toml`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/pyproject.toml) requires Python 3.12 or later (`.python-version` says 3.12).

| Package | Constraint |
|---|---|
| `factorio-learning-environment[mcp]` | `==0.4.3`, pinned because the patches use FLE internals |
| `fastmcp` | `==2.12.4` |
| `mcp` | `==1.16.0` |
| `pydocket` | `<0.17` |
| `pydantic` | `<2.12` |
| `a2a-sdk` | `<0.3.0` |
| `dulwich` | `>=1.2.22` |
