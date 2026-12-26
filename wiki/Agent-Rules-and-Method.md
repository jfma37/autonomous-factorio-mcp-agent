# Agent Rules and Method

[`CLAUDE.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/CLAUDE.md) is the rulebook Claude Code reads in every session. It was rewritten from a 68 KB guide ([`CLAUDE_old.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/CLAUDE_old.md), kept for reference) into a short, strict one, which saves roughly 15,000 tokens per turn.

## The rules in summary

| Section | Core rules |
|---|---|
| Startup | Read `fle://status`, `log.md`, `TODO.md`, `references/pro_ratios.md`. Look up manuals only when needed |
| Workspace | Notes go in `notes/`, `bugs/`, `experiments/`, `references/`, Markdown only, never `.py` files. No BOM |
| World | Vanilla 2.0 with four mods. No Space Age, enemies, pollution or cliffs, so no walls, turrets, radars or military science |
| Execution | No imports, small queries, capped batches, compact output, one window |
| Saving | `commit` at each milestone; never `game.server_save`; check the world is not empty first |
| Design | 20 SPM on red, green, blue, purple and yellow; consult ratios; build a starter mall before blue science |
| Space | Reserve zones, keep a 6-tile buffer, check before building |
| Scope | Do only the requested task, then stop |

`CLAUDE.md` asks Claude to speak in the first person ("we", "our factory").

## Micro-directives

Each prompt names one `TODO.md` item. Claude then:

1. Executes only that item.
2. Ticks it (`[x]`) in `TODO.md`.
3. Logs the bounding box and the input and output coordinates in `log.md`.
4. Stops.

The operator always knows the next safe step, and a failure costs one small task.

## Spatial zoning protocol

1. Reserve `(x_min..x_max, y_min..y_max)` in `log.md`, at least 6 tiles from existing builds.
2. Smelting columns feed a main bus that runs in one direction, with a 2-tile gap every 4 belts. Consumers stay on one side.
3. Run `get_entities` over the footprint first. If something is there, move the origin 10 tiles or more instead of removing belts.

## Bulk building

For large layouts: plan in Python, dry-run with `can_place_entity`, then build over RCON with `create_entity`. Late in the run this was faster and less fragile than long chains of API calls.

Note that `create_entity` places a building **without using items**. Some blocks were built taking the items out of the inventory by hand, others without consuming any. The log records which.

## Subagents

Four definitions are in [`.claude/agents/`](https://github.com/jfma37/autonomous-factorio-mcp-agent/tree/main/.claude/agents).

| Agent | Purpose | Tools |
|---|---|---|
| `factorio-spatial-reasoning-agent` | Routing belts, pipes and power; verifying coordinates | `execute`, `commit`, `read_resource` |
| `factorio-inspector-agent` | Factory analysis, bottlenecks, supply checks | all `factorio-fle` tools |
| `factorio-prototyping-agent` | Designing and testing components in isolation | all `factorio-fle` tools |
| `factorio-automation-agent` | Scaling prototypes into large systems | all `factorio-fle` tools |

`CLAUDE.md` recommends the spatial reasoning agent for circuits, oil and science arrays.

## Who did what

| The operator | Claude |
|---|---|
| Chose the goal, mods and 20 SPM target | Planned and built in small steps |
| Wrote `CLAUDE.md`, `TODO.md` and the ratio reference | Measured, logged and re-sized |
| Patched the tooling, wrote helper scripts, restarted servers | Diagnosed bottlenecks |
| Decided when to restore, retry or start over | Wrote repair routines and turned failures into rules |
| Watched through the spectator client and redirected | |

## How the method evolved

1. **Big prompts** stalled after a few minutes.
2. **Micro-directives** fixed that.
3. **A lean rulebook** cut the per-turn cost.
4. **Zone map and ratios** meant layouts rarely collided.
5. **Faster tooling** took `execute` from over 120 seconds to 1 or 2.
6. **RCON-first building** for large layouts.
7. **Checklists** grew after each world wipe.

## Advice recorded for the next agent

From [`RETROSPECTIVE.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/RETROSPECTIVE.md), the abilities where this run stalled:

- **Recovering state:** notice a wiped or partial world and rebuild what was lost without being told.
- **Verifying:** cross-check stale or contradictory output before acting.
- **Adapting tools:** move to a more reliable path when a tool is slow or wrong, and document it.
- **Long-horizon bookkeeping:** keep coordinates, filters and lessons in files that survive resets.
- **Quantitative design:** size from recipe maths, then measure.
- **Unfamiliar content:** in heavy mods, read the game's own data before designing.
- **Staying in scope:** one task, then stop, with the log updated.
