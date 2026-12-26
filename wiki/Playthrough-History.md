# Playthrough History

Summarised from [`RETROSPECTIVE.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/RETROSPECTIVE.md), [`log.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/log.md) and the reference files. Dates are those recorded in the project.

## Runs

| Run | Dates (2026) | Outcome |
|---|---|---|
| Run 1 | Nov 25 to 26 | Reached early oil, then the workspace was reset |
| Run 2 | Dec 2 to 6 | Rocket launched |

On Dec 2 a `/mcp` restart wiped the first progress of run 2 (phases 0.2 to 4.1), which was then rebuilt. The notes of that lost attempt survive as [`reference_log.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/reference_log.md) and [`reference_TODO.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/reference_TODO.md).

## Timeline of run 2

| Date | What happened |
|---|---|
| Dec 2 | Start in micro-directive mode. A `/mcp` restart wipes the world. `game.server_save` found to crash the server; far-reach found not to apply to the agent. Phases 0 to 4.3 |
| Dec 3 | Oil unblocked by two pumpjacks 420 tiles away; steel; 96 steel furnaces; dual-lane ore with outer coal; circuits; crude pipeline and the 300-tile stall; refining; red circuits; blue science |
| Dec 3 to 5 | 36 MW power; bricks; purple science; audit finds oil field B missing; cracking; 10 labs |
| Dec 5 | Processing units and batteries; second circuit block; copper outpost; more plastic and advanced circuits |
| Dec 6 | Yellow science; an audit finds 0 SPM from an empty research queue; oil expansion; steel and rail fixes; lab modules; rocket fuel, silo, satellite, **launch** |

## Checkpoint tags

The tags are listed as records of the run. The checkpoints themselves are local and not in the repository. Some names sit one commit off their state.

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

`log.md` gives other hashes for a few of these (for example `4.1-red-science` as 39f8a915 and `4.3-mall-built` as 842f6efa), probably because of the one-commit offset.

## Bottlenecks, in the order they appeared

1. **Labs.** 6 labs gave about 9 to 13 SPM while every assembler was full. 13 labs with speed research cleared 20.
2. **Plastic and petroleum.** Basic refining gave 18 petroleum/s. It took cracking, 3 more refineries and 4 plastic plants.
3. **Electronic circuits.** Processing units starved the first block.
4. **Belt lanes.** Advanced circuits filled both lanes of the engine belt, and engines leaked down circuit branches after a restore.
5. **Steel and rails.** A fast input belt doubled steel; two more inserters unblocked rails.
6. **Yellow science.** Too few low-density structure machines, then too little copper.
7. **The research queue.** After any restore, nothing else mattered until it was refilled.

## Where the plan was adjusted

| Item | Planned | Built |
|---|---|---|
| 0.2 Main bus | x -8..14 | Moved to x 24..30, because the steam plant was in the way |
| 4.1 and 4.2 | AM2 | AM1 with one extra machine, until AM2 was researched |
| 4.4 Research | All 8 | Oil technologies had to wait for a working pumpjack |
| 6.2 Oil | 4 refineries, advanced | 2 basic refineries first; advanced after blue science |
| 6.3 Red circuits | 14 machines | 6 first, a second block later |
| 7.3 Purple | 20 SPM | About 10 SPM at first, fixed later |
| 7.5 Yellow | 20 SPM | 5.4 SPM at first, then about 22 to 24 |

## Mistakes recorded

- An offshore pump placed on dry land because a placement check was wrong for scripts.
- A reversed underground pair that starved steel.
- Splitter priority set on the wrong side.
- A first list of available research built with the wrong iteration.
- About 540 bricks and a chest of 3,110 batteries destroyed while moving items.
- An empty world committed as the newest checkpoint (`prebuild-checks`; never restore it).

## The operator's view

From `RETROSPECTIVE.md`:

> "The overall supervision process while you played the game was engaging as a complete coding novice. I understood workflows and trial-and-error'd a lot to fix eventual issues that came up."

> "Honestly, the whole playthrough stood out. I never could have imagined this was possible, and directing you when you got stuck was an incredible process."

> "Using this whole run as a benchmark, I'd want AI agents in general to be more proficient with modded environments and even be capable of handling more complex tasks."

## After the launch

Pull requests #9 to #13 (merged 2026-12-23) cleaned up the repository and moved the tooling fixes into `fle_patches.py`, with tests. See [Development](Development.md#history-after-the-run).
