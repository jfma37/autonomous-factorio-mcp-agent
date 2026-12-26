# Ratios and Sizing

Two sources exist: the planned ratios in [`references/pro_ratios.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/references/pro_ratios.md) and the as-built numbers in Appendix A of [`TODO.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/TODO.md). **When rebuilding, use "as built".** *(calc)* marks values from recipe maths rather than measurement.

## Rate cheat sheet

| Item | Rate |
|---|---|
| Yellow belt | 15/s (7.5/s per lane) |
| Fast belt | 30/s (15/s per lane) |
| Crafting speed | AM1 0.5, AM2 0.75, AM3 1.25 |
| Steel or electric furnace | speed 2 |
| Electric drill | 0.5 ore/s before mining productivity |
| Steel furnace | 0.625 plates/s; 0.125 steel/s from plates |
| Cable AM2 | 3 cable/s |
| Electronic circuit AM2 | 1.5/s, uses 4.5 cable/s, so 3 cable : 2 circuit |
| Advanced circuit AM2 | 0.125/s (AM3 0.21/s *calc*); 1 cable AM2 feeds 6 |
| Processing unit AM2 | 0.075/s |
| Engine AM2 | 0.075/s |
| Plastic plant | 2 plastic/s from 20 petroleum/s and 1 coal/s |
| Science per AM2 | red 9/min, green 7.5, blue 3.75, purple 6.4 *(calc)*, yellow 6.4 *(calc)* |
| Labs | units/min = labs x (1 + lab speed bonus) x 60 / unit seconds |

One lane is the real limit for anything that rides a single lane.

## Mining, smelting, power

| Item | Planned | As built | Why it changed |
|---|---|---|---|
| Iron drills | 37 for 18.5/s | 67, feeding 2 columns of 24 steel furnaces plus a steel column | 16 drills per 7.5/s lane, two lanes per column. Measured 14.99 and 14.95 plates/s |
| Copper | 30 drills, 24 furnaces | 29 drills and 24 steel furnaces (14.6/s), plus an outpost of 28 drills and 24 electric furnaces (15/s) | Circuits outgrew one belt |
| Furnace fuel | coal on the ore belt | Separate outer coal belts with long-handed inserters (144 for 96 furnaces) | Coal on the ore belt capped ore at 7.5/s |
| Steel | 23 furnaces, 2.8/s | 24 steel furnaces with a **fast** input belt, 3/s | Plates on one yellow lane gave only 1.5 steel/s |
| Coal | 17 drills | 21 drills (10.5/s) | More taps. The bus coal lane caps boilers at about 30 MW |
| Stone | 4 drills, 3 steel furnaces | The same for bricks, plus 5 drills for rail stone | Rails use raw stone |
| Power | 1:20:40, 36 MW | As planned, in two steps (18 MW first) | Measured draw stayed far below 36 MW |

## Circuits and bus

| Item | Planned | As built | Why |
|---|---|---|---|
| Electronic circuits | 6/s | 12/s (two 10-machine blocks, each two 3:2 units) | Processing units, advanced circuits and yellow science starved the first block |
| Advanced circuits | 14 AM2, 1.75/s | 12 machines in two blocks of 6 with one cable machine each, 1.5/s, upgraded to AM3 | Plastic was the limit. Each block needs 1.5 plastic/s |
| Main bus | iron (2 lanes), copper, coal | One belt each for iron, copper, coal, steel, a gap, circuits | Shared lanes needed crossings |

## Oil

| Item | Planned | As built | Why |
|---|---|---|---|
| Pumpjacks | 3 to 4 | 8 (2 near, 6 about 385 tiles further west) | Demand |
| Pipeline | | A powered pump at least every 280 tiles | Segments over about 300 tiles stall |
| Refining | 8 advanced : 2 heavy : 7 light cracking | 2 advanced refineries with 4 crackers, plus 3 basic refineries | Cheap extra petroleum: each basic refinery gives 9/s |
| Plastic | 1 plant per 12 AC machines | 4 plants, each with its own coal inlet | **The hardest ceiling of the factory** |
| Sulfur, acid, lubricant | 1 sulfur, 1 acid | 1 of each | Lubricant feeds electric engines |

About **6.2 plastic/s** is needed for 20 SPM of blue, purple and yellow together.

## Science

| Pack | Planned | As built | Why |
|---|---|---|---|
| Red | 3 AM2, 1 gear | 4 AM2, 2 gear | 36 SPM; never the limit |
| Green | 3 AM2 | 4 AM2 | 30 SPM. Basic inserters limited input, all upgraded to fast |
| Blue | 6 AM2, 5 engine, 1 pipe | 6 blue, 5 engine, 1 pipe, 1 gear | 22.5 SPM. Engines and advanced circuits need separate lanes |
| Purple | 4 AM2, 1 each of furnace, module, rail | 4 AM2, 1 each of furnace, module, iron stick, rail (3 output inserters) | One output inserter capped rails at 150/min |
| Yellow | 4 AM2, 2 frame, 2 LDS, 3 PU | 4 yellow AM2, 2 frame AM3, 1 electric engine AM3, 5 LDS AM3, 6 PU AM2 | LDS is one per pack; 2 machines gave 5.4 SPM |
| Labs | 6 | 13, speed +90%, 2x productivity module 1 each | 6 labs gave 9 to 13 SPM, 10 gave 15 |

## Rocket budget

About 720 each of low-density structure, rocket fuel and processing units for 100 rocket parts with 4x productivity module 3, plus one satellite.

## Build order that worked

1. Size the labs for the SPM target.
2. Size plastic and petroleum.
3. Size circuits.
4. Build the science blocks.
5. Keep the research queue stocked, or every belt backs up.
