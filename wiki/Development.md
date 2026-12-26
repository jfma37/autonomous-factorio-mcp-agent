# Development

## Repository map

| Path | What it is |
|---|---|
| `README.md` | Setup, architecture, tooling fixes, prompts |
| `CLAUDE.md` | Current agent rulebook |
| `CLAUDE_old.md` | The earlier, long FLE guide |
| `TODO.md` | Task list and as-built appendix |
| `log.md` | Engineering log of the run |
| `RETROSPECTIVE.md` | Review of the run |
| `reference_TODO.md`, `reference_log.md` | Notes of the attempt lost on Dec 2 (up to phase 4.1) |
| `references/pro_ratios.md` | Planned ratios |
| `docs/images/` | Screenshots |
| `run_mcp.py` | MCP launcher |
| `fle_patches.py` | Runtime patches to FLE |
| `setup_local.py` | Creates local config and enables the Git hook |
| `docker-compose.yml` | The Factorio server |
| `config/` | Server and map configuration |
| `mods/` | Mod list and the modified far-reach |
| `scenarios/` | Map scenarios |
| `tests/` | Regression tests |
| `.claude/` | Settings, subagents and the auto-push hook |
| `.githooks/pre-commit` | BOM check |
| `.github/workflows/byte-order-marks.yml` | The same check on pull requests |
| `.mcp.json.example` | MCP server registration |
| `.editorconfig`, `.gitattributes`, `.gitignore`, `.python-version` | Project settings |
| `pyproject.toml`, `uv.lock` | Dependencies |
| `LICENSE`, `NOTICE` | Apache 2.0 and attribution |

## Tests

```shell
uv run python -m unittest discover tests
```

The tests in `test_fle_patches.py` need Docker and take a minute or two. They start a **temporary copy** of the project with its own container, ports, password and checkpoints, so your factory is not touched, even while it is running. The mod zips in `mods/` are copied along. Do not give a test container a name containing `factorio_`.

| Area | Covers |
|---|---|
| Server | Open game port needs verification; other FLE projects do not find the server |
| Windows (several sessions) | Only one can use the server |
| Checkpoints | Buildings beyond 500 tiles; starting from a save; settings; variables; any name |
| Execute | Misspelled calls; variable changes; `break` and `continue`; functions; `exit`; `view_code` |
| Entities | Large factory within the time limit; `prototype=` filter; underground belts of any length |
| Resources | Status; recipes; rendering disabled; no disabled tool recommended; a manual for every method; agents can read manuals |
| Pre-commit | A BOM stops a commit; existing hooks are kept (needs only Git) |

GitHub Actions runs only the BOM check on pull requests, not this suite.

## Changing the patches

- FLE is pinned at 0.4.3. Review `fle_patches.py` before raising the version.
- Change behaviour in `fle_patches.py`, never inside `.venv`.
- Run the tests after every change.
- Subagent files may only name `factorio-fle` tools that the server offers; a test checks this.

## Byte order marks

Windows PowerShell 5.1 adds a BOM to files written with `-Encoding UTF8`. `.githooks/pre-commit` searches staged text files for one and stops the commit, printing the PowerShell command that removes it. `setup_local.py` turns the hook on unless the clone has hooks of its own. The GitHub workflow runs the same script.

`.gitattributes` keeps the hook with LF line endings, because a shell script with CRLF does not run.

## Secrets

`config/rconpw`, the server settings, the whitelist, admin and ban lists, `.mcp.json`, `.env`, `saves/` and `.claude/settings.local.json` are ignored by Git. Never print the RCON password or write it into a tracked note.

## History after the run

| PR | Merged | Content |
|---|---|---|
| [#9](https://github.com/jfma37/autonomous-factorio-mcp-agent/pull/9) | 2026-12-23 | Issues #1 to #8: patches into the repository, opt-in auto-push, local-only server, clean repository |
| [#10](https://github.com/jfma37/autonomous-factorio-mcp-agent/pull/10) | 2026-12-23 | Checkpoints, `execute` and setup fixes |
| [#11](https://github.com/jfma37/autonomous-factorio-mcp-agent/pull/11) | 2026-12-23 | `prototype=` filter for `get_entities` |
| [#12](https://github.com/jfma37/autonomous-factorio-mcp-agent/pull/12) | 2026-12-23 | Slow answers, second windows, second servers, checkpoint names |
| [#13](https://github.com/jfma37/autonomous-factorio-mcp-agent/pull/13) | 2026-12-23 | Load FLE's scripts again after a start from a save |

The eight issues behind PR #9:

1. Ship the missing FLE patches through `run_mcp.py` so fresh clones work.
2. Make the auto-push hook opt-in, branch-safe and scoped.
3. Reconcile conflicting save and `render()` instructions.
4. Fix fresh-clone Docker and mod setup.
5. Bind ports to localhost and externalise the RCON password.
6. Strip byte order marks.
7. Align subagents and MCP configs, and retire unused hooks.
8. Remove duplicate scenarios and broken images, and update `NOTICE` and `pyproject.toml`.
