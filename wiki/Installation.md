# Installation

Install this repository by following the steps below, **not** the instructions of the upstream projects it started from. Those start a different server without these mods and patches.

## Prerequisites

| Tool | Notes |
|---|---|
| [Docker](https://docs.docker.com/get-started/get-docker/) | Runs the headless server. The container is limited to 4 CPUs and 8 GB RAM |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | Manages Python 3.12 and the dependencies |
| Claude Code | The agent |
| Factorio 2.0.73 client | Only if you want to watch |
| Git | Needed for the pre-commit hook and the optional auto-push |

The run was done on Windows 11. The upstream FLE assumed Linux, which is one of the things this repository works around.

## Steps

Run all commands in the project folder.

### 1. Install the Python environment

```shell
uv sync
```

### 2. Create your local config

```shell
uv run python setup_local.py
```

The script creates `.mcp.json` and the files in `config/` from their `.example` versions, and writes a random RCON password into `config/rconpw`. It only creates what is missing, so it is safe to run again. It also points Git at `.githooks/`, unless your clone already has hooks of its own.

### 3. Add your Factorio username

Put it in `config/server-whitelist.json` and `config/server-adminlist.json`. Without it the server will not let you join, and you cannot run the camera script.

### 4. Download three mods into `mods/`

Downloading from the Mod Portal needs a Factorio account. Take exactly these versions, because newer releases of two of them target Factorio 2.1.

| Mod | Version | Download |
|---|---|---|
| Enable all Feature Flags | 1.0.2 | [enable-all-feature-flags](https://mods.factorio.com/mod/enable-all-feature-flags/downloads) |
| Infinite Resources | 0.4.9 | [sonaxaton-infinite-resources](https://mods.factorio.com/mod/sonaxaton-infinite-resources/downloads) |
| Squeak Through 2 | 0.1.5 | [squeak-through-2](https://mods.factorio.com/mod/squeak-through-2/downloads) |

The fourth mod, `far-reach` 2.0.2, is already in the repository because its defaults are changed.

> The server also starts without the downloaded mods and does not complain, but the world is then not the one `CLAUDE.md` describes.

### 5. Start the server

```shell
docker compose up -d --wait
```

The command returns once RCON is listening. If you later change `config/rconpw`, run `docker compose restart`, because the password is read at start.

### 6. Set up the spectator client (optional)

Copy everything in `mods/` into the mods folder of your Factorio 2.0.73 client so both sides run the same mods.

## First session

Start Claude Code in the project folder:

```shell
claude --model sonnet --effort medium
```

`/mcp` should show `factorio-fle` as connected. **The first tool that touches the game empties the world**, so `restore` a checkpoint right after it if you have one. See [Operating Guide](Operating-Guide.md).

## Running two copies on one computer

Give the second copy its own folder name and create a `.env` file next to its `docker-compose.yml`:

```shell
GAME_PORT=34198
RCON_PORT=27001
```

Then run `docker compose up -d --wait`. Do this **before the first checkpoint**, because checkpoints are stored per RCON port. Each copy connects only to the server of its own folder.

## Letting others join

Both ports are bound to `127.0.0.1`, so only your computer can reach the server. With `require_user_verification` off (the default), the server does not check who a player is and the whitelist only compares names. To open the game port:

1. Set `require_user_verification` to `true` in `config/server-settings.json`. Everyone then needs a Factorio account and the server needs an internet connection to start.
2. Add their usernames to `config/server-whitelist.json`.
3. Add `GAME_ADDRESS=0.0.0.0` to `.env` and run `docker compose up -d --wait`.

The server refuses to start if step 1 is skipped, and `docker compose logs` says why. **Never expose the RCON port**: with its password anyone can do anything in the game.

## Text encoding on Windows

Do not write project files with `>`, `Out-File` or `Set-Content` in Windows PowerShell 5.1. It either adds a byte order mark (BOM) or does not write UTF-8 at all. Use PowerShell 7 (`pwsh`), or:

```powershell
[IO.File]::WriteAllText("$PWD\log.md", $text, [Text.UTF8Encoding]::new($false))
```

The pre-commit hook and a GitHub check reject files with a BOM. See [Development](Development.md#byte-order-marks).

## If you once edited FLE inside `.venv`

uv's cache may carry your edits into every new environment. Close all Claude Code windows, then:

```shell
uv cache clean factorio-learning-environment
uv sync --reinstall-package factorio-learning-environment
```

`pyproject.toml` now sets `link-mode = "copy"` so that new edits stay out of the cache.
