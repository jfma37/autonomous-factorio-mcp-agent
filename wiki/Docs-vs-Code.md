# Docs vs Code

Places where the repository's documents disagree with the code, with each other, or are out of date, as of commit `c81f89b`. The wiki follows the code.

## Behaviour

| Topic | Documents say | Actually |
|---|---|---|
| Game speed | README: the scenario runs the server at 4x. `CLAUDE.md`: re-apply speed 4 after restore | The scenario sets 4 once on a new map, but FLE sets **10** when it connects and after every restore. 4 applies only once you set it over RCON |
| `sleep()` | Read as seconds of waiting | The wait is computed for speed 10. After lowering the speed over RCON it covers proportionally less game time |
| `throughput-task` prompt | Offered by the server | Fails, because it calls a method FLE 0.4.3 does not have |

## Records

| Topic | Documents say | Actually |
|---|---|---|
| Final checkpoint | README and RETROSPECTIVE: tag `rocket-launched` | Checkpoints are not in the repository. That tag also predates the checkpoint rewrite, so it lacks far-away buildings and several settings |
| `TODO.md` completion | README: every item is checked off | Item 4.4 is still marked `[~]` with a note that advanced oil processing is missing. `log.md` shows it was researched later (6.5) |
| Commit count | README: 96 commits, mostly auto-saves | `main` holds 81 commits, 18 of them auto-saves, and starts on 2026-12-05, after the run began |
| Labs | `CLAUDE.md` and `pro_ratios.md`: 6 labs | 13 were needed |
| Ratios | `pro_ratios.md` and `CLAUDE.md` section 5: standard ratios | `TODO.md` Appendix A has what reached 20 SPM, and `CLAUDE.md` says to prefer it |
| TODO text | Several ticked items describe the planned build (for example 6.2 with 4 advanced refineries) | The build differs; `log.md` records each adjustment |

## Smaller points

| Topic | Note |
|---|---|
| Auto-push targets | `CLAUDE.md` lists `experiments/` as a notes folder, but the hook does not commit it |
| Tool list | The README architecture sketch names `execute`, `commit` and `restore`; see [MCP Tools and Resources](MCP-Tools-and-Resources.md) for the full set |
| `scenarios/default_lab_scenario` | Present but not loaded by `docker-compose.yml` |
| Challenge numbering | README's list of fixes has 14 before 13 |

## Not verified

- The throughput figures, coordinates and incident accounts come from the project's records and were not re-measured.
- Behaviour was read from the source; the game was not run to write this wiki.
