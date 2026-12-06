# Playthrough Retrospective: Claude Plays Factorio to a Rocket Launch

*Written after the launch, from `log.md`, `TODO.md`, the FLE checkpoint tags, the git history and the human operator's own answers. Claude does not remember earlier sessions, so its account in section 8 is reconstructed from those records rather than recalled.*

## 1. TL;DR
- **Result:** All of `TODO.md` Phases 0-8 done. A satellite rocket was launched (`rockets_launched = 1`). Final checkpoint: tag `rocket-launched`, hash `5fe0938d`.
- **Setup:** Claude Code (mostly Sonnet 5.5, medium effort) driving a Dockerised headless Factorio 2.0 server through the Factorio Learning Environment (FLE) over an MCP bridge, with a live spectator client for the human.
- **Method that worked:** one small `TODO.md` item per prompt ("Execute 5.1 ... and stop"), every result logged in `log.md`, a short strict `CLAUDE.md`, and checkpoints with `commit`/`restore`.
- **Human operator:** a Factorio veteran and complete coding novice who learned to patch the tooling by trial and error while the run was going on.

## 2. Final state of the factory
| Area | As built |
|---|---|
| Science (free lab draw) | red 36, green 30, blue 22.5, purple 25, yellow ~24 packs/min |
| Labs | 13 labs, lab-speed research, 2x productivity-module-1 in each |
| Power | 1 pump : 20 boilers : 40 engines = 36 MW |
| Ore | ~67 iron drills feeding 2 smelter columns + a steel column, 29 home copper drills, a second copper outpost (28 drills, 24 electric furnaces, ~720-belt trunk), 21 coal drills |
| Oil | 8 pumpjacks across two fields, 3 pumps keeping each pipe segment under ~280 tiles, 2 advanced + 3 basic refineries, 4 plastic plants |
| Circuits | 4 green-circuit blocks (12 electronic circuits/s), 12 advanced-circuit assemblers, 6 processing-unit assemblers |
| Rocket | silo with 4x productivity-module-3, 4 rocket-fuel assemblers, satellite built and loaded |
| Scale | ~1,100 powered machines and ~150 paired underground belts at the yellow-science stage |

The "as built vs standard" ratio table, and why each number moved, is in `TODO.md` Appendix A.

## 3. Timeline
| Date (2026) | What happened |
|---|---|
| Nov 25-26 | **Run 1.** First attempt with its own phase list, reached early oil. Workspace reset afterwards. |
| Dec 2 | **Run 2 starts** in "micro-directive" mode. A `/mcp` restart wipes the world (phases 0.2-4.1 are rebuilt). `game.server_save` found to crash the server; autosave disabled; far-reach found not to apply to FLE's agent. |
| Dec 2 | Phases 0-4: zone map, burner loop, steam plant, power grid, 2 labs, 30 iron + 29 copper drills, smelting columns, main bus, red and green science, the mall. A tool timeout and a world wipe happen here. |
| Dec 3 | Phase 4.4-6: oil unblocked by two pumpjacks 420 tiles away, steel line, 96 steel furnaces, dual-lane ore, outer coal belts, 5.3 green circuits, 6.1 crude pipeline (the 300-tile stall), 6.2 refining, 6.3 red circuits, 6.4 blue science. More wipes and restores. |
| Dec 3-5 | 7.1 36 MW power, 7.2 bricks, 7.3 purple science, a full audit that finds oil field B missing after a restore, advanced oil with cracking, 10 labs and the purple route. |
| Dec 5 | 7.4 processing units and batteries, a second green-circuit block, the copper outpost, plastic plant 2, advanced-circuit block 2. |
| Dec 6 | 7.5 yellow science (6, then ~22-24 SPM), an SPM audit that finds the queue empty and blue dead, oil expansion, steel and rail fixes, 7.6 lab modules, then Phase 8: rocket fuel, silo, satellite, launch. |

Checkpoint tags, as listed by FLE (note the tag-offset quirk in section 6; some hashes sit one commit off their name):

| Step | Tag | Hash | Step | Tag | Hash |
|---|---|---|---|---|---|
| 1.1 | `1.1-coal-loop` | 03c3a041 | 6.1 | `6.1-crude-oil` | 8e1b24ea |
| 1.2 | `1.2-starter-mines` | 1b10c445 | 6.2 | `6.2-oil-plant` | dfbc24ef |
| 2.1 | `2.1-steam-plant` | b648f653 | 6.3 | `6.3-red-circuits` | c8a50711 |
| 2.2 | `2.2-power-backbone` | faa43a8b | 6.4 | `6.4-blue-science` | 38922f66 |
| 2.3 | `2.3-labs` | 0f026324 | 7.1 | `7.1-power-36mw` | e86cf2b8 |
| 3.1 | `3.1-iron-smelting` | b4ac03e3 | 7.2 | `7.2-stone-bricks` | 0b547625 |
| 3.2 | `3.2-copper-smelting` | 75edea86 | 7.3 | `7.3-purple-science` | cd53f947 |
| 3.3 | `3.3-main-bus` | 05bd53df | 7.4 | `7.4-blue-circuits` | 4c5b5af0 |
| 4.1 | `4.1-red-science` | 5c3bfd4e | 7.5 | `7.5-yellow-22spm` | f6c7e57a |
| 4.2 | `4.2-green-science` | 39f8a915 | 8.1 | `8.1-rocket-fuel` | 6ecc9193 |
| 4.3 | `4.3-mall-built` | 760b0e86 | 8.2 | `8.2-rocket-silo` | a3bc960c |
| 5.1 | `5.1-steel-built` | 7491940e | 8.3 | `8.3-satellite` | 03adcdb7 |
| 5.2 | `5.2-steel-furnaces` | 1d3a73bf | 8.4 | `rocket-launched` | 5fe0938d |
| 5.3 | `5.3-green-circuits` | f5a51b5f | | | |

## 4. Roles: who did what
**The human**
- Chose the goal (vanilla rocket launch, no Space Age), the mod stack and the 20 SPM target.
- Wrote and rewrote `CLAUDE.md`, `TODO.md` and the ratio reference.
- Patched the FLE tooling: faster `execute()`, socket recovery after timeouts, helper functions, a launcher that keeps the MCP handshake clean, longer timeouts.
- Wrote custom Python and Lua scripts when Claude got stuck, restarted servers, and decided when to restore, retry or start over.
- Watched live through the spectator client and redirected Claude when it drifted.

**Claude**
- Planned and built the factory in small steps, measured results, and logged them.
- Diagnosed bottlenecks (labs, plastic, circuits, lanes, steel, rails, copper) and sized fixes from recipe maths and measurements.
- Wrote repair routines for restores and turned each hard lesson into a rule in `log.md` and its memory notes.

## 5. How the method evolved
1. **Big prompts, short life.** The first approach was asking for entire processes in one prompt. They stalled after a few minutes (timeouts, lost state), and the operator had to untangle them.
2. **Micro-directives.** Each prompt became "Execute item N from `TODO.md` and stop". Claude logs the bounding box and endpoints, ticks the box and stops, so the operator always knows the next safe step.
3. **A lean rulebook.** The original `CLAUDE.md` (~68 KB, ~17,000 tokens per turn) became ~7 KB. Manuals are looked up on demand instead of dumped.
4. **Zone map and ratios.** `log.md` reserves non-overlapping zones with a 6-tile buffer, and `references/pro_ratios.md` supplies the math, so layouts rarely collided.
5. **Faster tooling.** `execute()` dropped from 120+ seconds to 1-2 seconds after the per-call state serialization and extra RCON round-trips were removed. Game speed 4 shortened waits.
6. **RCON-first building.** Late in the run, large layouts were planned in Python, dry-run checked, then built over RCON. This was faster and less fragile than long chains of in-game API calls, and it fit the repair-after-restore routine.
7. **Checklists instead of surprises.** Each wipe produced a longer post-restore checklist (see section 6 and `CLAUDE.md` section 7).

## 6. Incident catalogue
| # | Symptom | Cause | Fix / rule |
|---|---|---|---|
| 1 | World empty after `/mcp` reconnect or container restart | FLE start/stop calls a reset; containers restart from old saves | `restore(<hash>)` then the repair routine; the operator later disabled the reset in the startup script |
| 2 | `execute()` returns only `player` after a timeout | Unscoped `get_entities`, lab `get_entity` or a slow call left stale output on the RCON socket | Scoped queries (radius <= 30), automatic socket recovery in the tool wrapper, wired `reconnect()` |
| 3 | Server crash: `Cannot serialise lua functions` | Autosave or `game.server_save` while FLE keeps functions in `storage` | `autosave_interval: 0`; use FLE `commit`/`restore` |
| 4 | Agent can't reach distant targets | far-reach mod only affects connected players, not FLE's scripted character | Force bonuses set over RCON after every restart or restore |
| 5 | Items not flowing after a restore | Every underground belt comes back unpaired, or with its input at the downstream end | RCON repair that re-pairs and checks direction, not just pairing |
| 6 | MCP server hangs | Placing splitters through the FLE API | Place splitters over RCON |
| 7 | Wrong items on belts after a restore | Splitter filters and output priorities are wiped | Keep a list of all filter splitters; re-apply after each restore |
| 8 | Oil pipeline accepts no fluid | Connected fluid segment > ~300 tiles | Powered pump every <= 280 tiles |
| 9 | Remote builds missing after a restore | Entities in far chunks did not come back (oil field B) | Compare entity counts of remote builds after each restore |
| 10 | `commit()` exceeds 600 s | High game speed starves RCON serialization | `game.speed = 1` during a commit, no other calls, then back to 4 |
| 11 | Tag restores the wrong state | `view_history` tag names sit one commit off | Restore the newest hash, then repair and re-queue research |
| 12 | Empty world saved as the newest checkpoint | A failed commit followed by a silent re-init | Verify the world is non-empty before every commit; never use tag `prebuild-checks` |
| 13 | Labs idle, every pack belt backed up | A restore empties the research queue | Re-queue research; keep the queue stocked |
| 14 | `render()` and lab `get_entity` freeze the server | Headless rendering / slow lab serialization | Never call them; verify labs through research progress |
| 15 | Silo shown as "preparing, 98 parts" at launch | Stale FLE entity status | Direct RCON query showed `rocket_ready`, 100 parts, satellite loaded |

## 7. The human's perspective
*These are the operator's answers, with only light typo fixes.*

**Watching Claude play.** "The overall supervision process while you played the game was engaging as a complete coding novice. I understood workflows and trial-and-error'd a lot to fix eventual issues that came up."

**Interventions.** "I had to intervene when MCP issues came up, tasks kept timing out, I had to manually make edits in directory files, construct custom Python and Lua scripts to help you, modify the whole initial CLAUDE.md that came packed from the cloned repo and write a new one for you to work with, with lots of custom implementation, and some other edits made because of adding and editing mods."

**Wipes and dead ends.** "I wiped some initial runs as I was still getting the hang of coding with you and coding manually. Some runs were not recoverable as I just gave up on trying to brute-force some fixes I didn't understand yet."

**What stood out.** "Honestly, the whole playthrough stood out. I never could have imagined this was possible, and directing you when you got stuck was an incredible process."

**Following the plan.** "Some steps on TODO.md weren't followed thoroughly but it wasn't a problem, and helped me understand how I should've directed you from the start."

**From big prompts to micro-directives.** "Initially, the process was different and, instead of micro directives, I tried asking for whole processes which would get stuck after just some minutes, and after realizing it, I tried changing my approach and giving you more specific tasks instead of 'Make a furnace smelting column and then x, then y, and then z.'"

**Hopes for the benchmark.** "Using this whole run as a benchmark, I'd want AI agents in general to be more proficient with modded environments and even be capable of handling more complex tasks."

## 8. Claude's account
*Reconstructed from the logs; I have no memory of the individual sessions.*

Most of this run was less about Factorio and more about operating a fragile remote system through a narrow pipe. I could only see the game through tool output, so the work was mostly: build a small thing, measure it, write down what was true. The log was my continuity. Each session began by reading it, and most of my useful behaviour came from entries I had written myself.

What I got wrong, as recorded:
- I lost time to my own errors: an offshore pump placed on dry land because a placement check lied for scripts, a reversed underground pair that starved steel for hours, splitter priorities set on the wrong side, a first list of "available" research built with the wrong iteration, and items destroyed while freeing inventory (about 540 bricks and a chest of 3,110 batteries).
- I spent hours on the oil pipeline before finding the ~300-tile limit, because the per-pipe numbers looked healthy and hid the symptom (full pumpjack output boxes).
- At the start of the SPM audit I measured 0 SPM: the research queue was empty after a restore. The factory was fine; the labs were idle.

What got better:
- Recovery turned from improvisation into a routine, because each wipe added a check (reach bonuses, undergrounds, splitter filters, far builds, research queue).
- I stopped trusting a single source. The launch is the clean example: FLE said the silo was still preparing; a direct query said it was ready, so I checked before calling `launch_rocket()`, then watched the count go 0 to 1.
- Bottleneck hunting got more disciplined: measure the real flow, find the first starved stage, fix that, re-measure. The order was labs, plastic, electronic circuits, belt lanes, steel and rails, then yellow science's copper.

What I'd tell my next session:
1. Read `log.md` first and trust measured numbers over planned ones.
2. After any restore, run the checklist before touching anything else.
3. One item at a time; stop when the item is done.
4. If a tool answer looks too tidy, ask the game another way.

## 9. Bottleneck chronicle
In the order that each one capped the science rate (details in `TODO.md` Appendix A.5):
1. **Labs.** 6 labs gave ~9-13 SPM while every assembler sat full. 10 labs capped at 15, 13 labs with speed research cleared 20.
2. **Plastic / petroleum.** Basic refining gave 18 petroleum/s. Advanced oil with cracking, 3 extra basic refineries and 4 plastic plants were needed; 20 SPM of blue, purple and yellow wants ~6.2 plastic/s.
3. **Electronic circuits.** Processing units starved the first 6/s block, which led to a second block and the copper outpost.
4. **Belt lanes.** Advanced circuits filled both lanes of the engine belt, and engine units leaked down advanced-circuit branches after a restore. Fixed with dedicated lanes, side-loads and filter splitters.
5. **Steel and rails.** The steel column's single plate lane gave 1.5 steel/s; a fast input belt doubled it. A single rail output inserter capped purple at 15 SPM.
6. **Yellow science.** Low-density structure is 1 per pack: 2 assemblers gave ~6 SPM, 5 AM3 plus a second copper feed gave ~22-24.
7. **The research queue.** After any restore, nothing else mattered until it was refilled.

## 10. What a future agent needs to be good at
This is the part meant for the benchmark question: where this run stalled is where agents most need to improve, especially in modded environments.
- **Recovering state.** Detect a wiped or partially restored world, and rebuild exactly what was lost, without being told which parts vanished.
- **Verifying instead of assuming.** Cross-check stale or contradictory tool output with a second source before acting.
- **Tool adaptation.** Notice when a tool is slow, flaky or lying, and move to a more reliable path (here: RCON), then document it.
- **Long-horizon bookkeeping.** Keep coordinates, zones, filters and lessons in files that survive resets.
- **Quantitative design.** Size throughput from recipe maths and measure, because plans (the standard ratios) were wrong in several places.
- **Unfamiliar content.** In heavier mods such as Krastorio 2, Pyanodons or SeaBlock, recipes, machines and tech trees will not match training data. The agent has to read the game's own data before designing.
- **Staying in scope.** One task, then stop, with the log updated. That discipline is what made this run steerable by a beginner.

## 11. Where to look
- `README.md`: setup, architecture, tooling fixes, the prompts used.
- `TODO.md`: the task list, plus Appendix A with as-built ratios.
- `log.md`: the full engineering log, coordinates of every block, and every lesson in the order it was learned.
- `CLAUDE.md`: the current rulebook, including the lessons block.
- `references/pro_ratios.md`: the ratio reference.
