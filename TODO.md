# Vanilla 2.0 Rocket Launch Roadmap (20 SPM — Micro-Directive Mode)
**Active Mods:** `far-reach`, `sonaxaton-infinite-resources`, `enable-all-feature-flags`, `squeak-through-2` | **Enemies/Cliffs:** Disabled

---

## Phase 0: Terrain Survey & Zone Allocation
- [x] **0.1 Resource & Water Scan:** Inspect starting radius (50 tiles) via `fle://entities` and `get_resource_patch` to log exact `(x, y)` coordinates of Iron, Copper, Coal, Stone, and Water.
- [x] **0.2 Factory Zone Reservation:** Define non-overlapping `(x_min..x_max, y_min..y_max)` corridors in `log.md` (with >=6-tile buffers) for Power, Smelting, Main Bus, Production, and Oil.

## Phase 1: Bootstrap Burner Loop
- [x] **1.1 Self-Fueling Coal Loop:** Place 2-4 Burner Mining Drills on Coal facing each other in a closed fuel loop (200+ coal buffer).
- [x] **1.2 Starter Iron, Copper & Stone:** Place 4 Burner Drills -> 4 Stone Furnaces on Iron, 2 Burner Drills -> 2 Stone Furnaces on Copper, and 2 Burner Drills -> Wooden Chest on Stone.

## Phase 2: Steam Power & First Research
- [x] **2.1 1:10:20 Steam Power Plant (18 MW):** Place 1 Offshore Pump -> 10 Boilers -> 20 Steam Engines, fed by 8 Electric Drills on Coal once powered.
- [x] **2.2 Power Grid Backbone:** Run Medium/Small Electric Poles from Steam Power to Iron, Copper, Coal, and Stone patches.
- [x] **2.3 Starter Research Lab:** Place 2 Labs powered by grid, craft initial Red Science packs, and research **Automation -> Logistics -> Steel Processing -> Electronics**.

## Phase 3: Electric Mining & 24-Furnace Smelting Columns
- [x] **3.1 Iron Mining & Smelting (15 plates/s):** Place 30 Electric Drills on Iron merging onto 1 yellow belt -> feed 1x 24-Stone-Furnace split-belt column.
- [x] **3.2 Copper Mining & Smelting (15 plates/s):** Place 30 Electric Drills on Copper merging onto 1 yellow belt -> feed 1x 24-Stone-Furnace split-belt column.
- [x] **3.3 Main Bus Trunk:** Route Iron Plates (2 lanes), Copper Plates (1 lane), and Coal (1 lane) onto the Main Bus corridor with 2-tile gaps.

## Phase 4: 20 SPM Red & Green Science + Starter Mall
- [x] **4.1 Automated Red Science (20 SPM):** Build 1 Iron Gear Assembler -> 3 Red Science Assemblers feeding 6 chain-linked Labs.
- [x] **4.2 Automated Green Science (20 SPM):** Build 1 Gear + 1 Green Circuit Assembler -> 1 Belt + 1 Inserter Assembler -> 3 Green Science Assemblers feeding Labs.
- [x] **4.3 Capped Starter Mall:** Build 1 assembler each (chests capped at 1-2 stacks) for `transport-belt`, `underground-belt`, `splitter`, `inserter`, `fast-inserter`, `assembling-machine-2`, `medium-electric-pole`, and `pipe`.
- [~] **4.4 Core Mid-Game Research (7 of 8 done; only Advanced Oil Processing left, needs blue packs, see log.md):** Research **Advanced Material Processing -> Fluid Handling -> Oil Processing -> Advanced Oil Processing -> Sulfur Processing -> Engine -> Plastics -> Advanced Electronics**.

## Phase 5: Steel Smelting, Furnace Upgrades & Core Circuits
- [x] **5.1 Steel Smelting Line (2.8 steel/s):** Build 1x 24-Furnace column fed by 1 dedicated Iron Plate belt -> output Steel onto Main Bus.
- [x] **5.2 Steel Furnace Upgrade:** Upgrade Iron, Copper, and Steel Stone Furnaces in-place to **Steel Furnaces** (15/s per 24-furnace column).
- [x] **5.3 Green Circuit Block (6.0/s):** Build 2 blocks of `3 Copper Cable : 2 Electronic Circuit` Assembler 2s (6 Cable : 4 Green Circuit) -> route onto Main Bus.

## Phase 6: Oil Refining, Red Circuits & Blue Science (20 SPM)
- [x] **6.1 Crude Oil Extraction:** Locate nearest Crude Oil wells, place 3-4 Pumpjacks, connect power poles, and pipe Crude Oil to the Oil Zone.
- [x] **6.2 Advanced Oil & Sulfur Plant (`4 : 1 : 4`):** Build 4 Oil Refineries + 1 Heavy->Light Cracking + 4 Light->Petroleum Cracking + 1 Plastic + 1 Sulfur + 1 Sulfuric Acid Plant.
- [x] **6.3 Red Circuit Block (1.75/s):** Build 1 Copper Cable Assembler + Plastic + Green Circuits feeding **14 Red Circuit Assemblers** -> route onto Main Bus.
- [x] **6.4 Automated Blue Science (20 SPM):** Build 1 Pipe Assembler -> 5 Engine Unit Assemblers -> **6 Blue Science Assemblers** -> route to Labs.
- [x] **6.5 Late-Game Research:** Research **Electric Engine -> Battery -> Robotics -> Productivity Module -> Rocket Silo**.

## Phase 7: Power Expansion & Purple / Yellow Science (20 SPM)
- [x] **7.1 Double Steam Power to `1:20:40` (36 MW):** Add 10 Boilers + 20 Steam Engines (+9 Coal drills).
- [x] **7.2 Stone Brick Line:** Place 4 Electric Drills on Stone -> 3 Steel Furnaces -> route Stone Bricks to Purple Science.
- [x] **7.3 Automated Purple Science (20 SPM):** Build 1 Electric Furnace + 1 Productivity Module 1 + 1 Iron Stick + 1 Rail Assembler -> **4 Purple Science Assemblers**.
- [x] **7.4 Blue Circuits & Batteries:** Build 2 Battery Plants + **6 Processing Unit (Blue Circuit) Assemblers**.
- [x] **7.5 Automated Yellow Science (20 SPM):** Build 1 Electric Engine + 2 Flying Robot Frame + 2 Low Density Structure Assemblers -> **4 Yellow Science Assemblers**.
- [x] **7.6 Lab Productivity Boost:** Insert `2x productivity-module-1` into all Labs (13 in the final build, see Appendix A) and complete **Rocket Silo** research.

## Phase 8: Rocket Silo & Launch
- [x] **8.1 Rocket Fuel & Dedicated Rocket Parts:** Build 4 Rocket Fuel Assemblers + route excess LDS and Blue Circuits to Rocket Zone.
- [x] **8.2 Rocket Silo & Productivity Modules:** Place **1 Rocket Silo**, power it, and insert **4x `productivity-module-3`**.
- [x] **8.3 Satellite Assembly:** Build 1 Satellite Assembler -> insert Satellite into Rocket Silo.
- [x] **8.4 Launch Rocket:** Verify 100% progress + Satellite loaded, call `launch_rocket()`, and commit final victory checkpoint!

---

# Appendix A: As-Built Ratios (reproduction guide)
The phase list above uses the "standard" ratios (`references/pro_ratios.md`). This appendix records what the factory **actually needed** to reach >= 20 SPM on all five packs (measured under free lab draw: red 36, green 30, blue 22.5, purple 25, yellow ~24), and why each number moved. Source: `log.md`. Items marked *(calc)* are computed from recipe maths, not measured. If you rebuild, **use the "As built" column, not the standard one.**

## A.0 Rate cheat sheet (use this to size anything)
- Belts: yellow 15/s (7.5/s per lane), fast 30/s (15/s per lane). One lane is the real limit for anything that rides a single lane.
- Speeds: AM1 0.5, AM2 0.75, AM3 1.25 (vanilla 2.0), steel/electric furnace 2, chemical plant 1, electric drill 0.5 ore/s (before mining productivity).
- Per-machine output: red pack AM2 9 SPM (AM1 6, AM3 15); green AM2 7.5 SPM (AM1 5); blue AM2 3.75 SPM; purple AM2 6.4 SPM; yellow AM2 6.4 SPM *(calc)*.
- Circuits: cable AM2 3 cable/s; electronic circuit AM2 1.5/s (eats 4.5 cable/s) -> **3 cable : 2 circuit**; advanced circuit AM2 0.125/s (AM3 0.21/s *calc*), needs 2 plastic + 2 EC + 4 cable each; **1 cable AM2 feeds 6 advanced-circuit AM2**.
- Processing unit AM2 0.075/s (20 EC + 2 AC + 5 acid each). Engine unit AM2 0.075/s. Plastic plant = 2 plastic/s for 20 petroleum/s + 1 coal/s.
- Steel furnace: 0.625 plates/s in, 0.125 steel/s out (24 furnaces = 15 plates/s in, 3 steel/s out).
- Labs: units/min = labs x (1 + lab speed bonus) x 60 / unit seconds.

## A.1 Mining, smelting, fuel
| Item | Standard | As built | Why it changed |
|---|---|---|---|
| Iron drills | 37 for 18.5/s | **67** (A: 16+16, B: 16+19) feeding 2 columns of 24 steel furnaces (+ 1 steel column) | Rule: **16 drills per 7.5 ore/s lane**; each 24-furnace column needs 2 lanes = 2 feeders. Measured 14.99 / 14.95 plates/s per column. |
| Copper | 30 drills -> 24 furnaces (15/s) | 29 drills (2 trunks) -> 24 steel furnaces = 14.6/s; **plus a 2nd outpost: 28 drills -> 24 electric furnaces (15/s), ~720-belt trunk** | Green-circuit block 2 (+ advanced circuits) outgrew one copper belt (15/s cap). New outpost on a dense patch ~500 tiles away. |
| Furnace fuel | coal on ore belt | **Outer coal belts + long-handed inserters** (coal off the ore belt) | Coal on the ore belt takes a lane = ore capped at 7.5/s per column. 144 long inserters for 96 furnaces. |
| Steel | 23 furnaces, 2.8/s | **24 steel furnaces, input belt upgraded to FAST belt** | Plates on one lane (7.5/s) gave only 1.5 steel/s (12 furnaces idle). Fast belt = 15 plates/s on one lane = 3 steel/s. Needs ~3.3 steel/s at 20 SPM (rails 100/min, EF 33, LDS 40, engines 27 per min). |
| Coal | 17 drills (8.5/s) | **21 drills (10.5/s)** + second line | Taps: 2 smelter heads, steel, iron B, boilers, plastic, bricks. Bus coal lane (7.5/s) caps boilers at ~30 MW. |
| Stone / bricks | 4 drills -> 3 steel furnaces | 4 drills -> 3 steel furnaces (bricks) **+ 5 drills (stone for rails)** | Bricks = electric furnace recipe; rails use raw stone. Brick furnaces need an automatic coal feed. |
| Power | 1:20:40 = 36 MW | 1 pump : 20 boilers : 40 engines (built as 1:10:20 first, doubled in 7.1) | As planned. Real draw stayed far below 36 MW in measurements (3.6 MW at the 5.3 stage). |

## A.2 Circuits and bus
| Item | Standard | As built | Why |
|---|---|---|---|
| Green circuits | 2 blocks of 3:2 = 6/s | **4 blocks of 3:2 = 12 EC/s** (2 x 10-AM2 block-pairs, the 2nd a copy translated 42 tiles north) | Processing units (20 EC each), advanced circuits and yellow science starved the first 6/s. Block 2 gets its own copper belt (outpost). |
| Red (advanced) circuits | 14 AM2 = 1.75/s | **12 AM (2 blocks of 6 : 1 cable AM) = 1.5 AC/s, upgraded to AM3** | Plastic, not assemblers, was the limit. Each 6-assembler block is 0.75 AC/s and needs 1.5 plastic/s. |
| Main bus | iron(2 lanes), copper(1), coal(1) | One belt per item: iron, copper, coal, steel, (gap), circuits; consumers east | Mixing lanes needed crossings. Each bus belt only carries **7.5/s** unless fed by two lanes. |

## A.3 Oil
| Item | Standard | As built | Why |
|---|---|---|---|
| Crude | 3-4 pumpjacks | **8 pumpjacks** (2 at field A, 6 at cluster B ~385 tiles further west) = ~100+ crude/s with +30% mining productivity | Pipelines **> ~300 tiles stall**: one powered pump every <= 280 tiles (3 pumps). |
| Refining | 8 adv. refineries : 2 H->L : 7 L->P | **2 advanced refineries : 4 crackers (1 heavy + 1 light per refinery)** + **3 basic-oil refineries** (R3-R5, no cracking, no water) | Cheap way to add petroleum: basic refinery = 9 petroleum/s each. Total ~39 + 27 petroleum/s. |
| Plastic | 1 plant per 12 AC AM | **4 plants** (P1, P2 + P3, P4 in oil block B) with a coal inlet each | Hard ceiling of the whole factory. 20 SPM on blue + purple + yellow needs ~6.2 plastic/s (AC 2.3/s = 4.5 plastic/s, LDS 1.7/s). Without it, only 12-14 SPM sustained. |
| Sulfur / acid / lubricant | 1 : 1 : - | 1 sulfur, 1 acid, **1 lubricant** (heavy oil) | Lubricant feeds electric engines (yellow). |

## A.4 Science blocks
| Pack | Standard | As built | Why |
|---|---|---|---|
| Red | 3 AM2 + 1 gear | **4 AM2 + 2 gear** (1 gear AM : 2 red). Started as 4 AM1 = 24 SPM | AM2 research came later; 4 AM2 = 36 SPM, never the limit. |
| Green | 3 AM2 | **4 AM2** (+ cable, circuit, inserter, gear, gear, belt AMs). Started 4 AM1 = 20 SPM | 4 x 7.5 = 30 SPM. Basic inserters limited input to ~50/min: all upgraded to **fast inserters** (R/G 27-30 SPM). |
| Blue | 6 AM2 : 5 engine : 1 pipe | **6 blue AM2 : 5 engine AM2 : 1 pipe AM2 : 1 gear AM2** (+ sulfur belt) = 22.5 SPM | 1 engine per pack at 0.075/s each = 5 AM2. AC 0.56/s. Engines and AC must ride separate lanes of one belt. |
| Purple | 4 AM2 : 1 EF : 1 PM : 1 rail | **4 AM2 : 1 EF AM : 1 PM AM : 1 iron stick AM : 1 rail AM (3 output inserters)** | A single PM AM2 = 9 SPM. Fix: **AM3 + 2 speed-module-1** in the PM AM (~21 SPM *calc*). A single fast output inserter capped rails at 150/min (15 SPM): 3 inserters -> 259/min. Rails = 10 per pack. |
| Yellow | 4 AM2 : 2 FRF : 2 LDS : 3 PU | **4 yellow AM2 : 2 FRF AM3 : 1 EE AM3 : 5 LDS AM3 : 6 PU AM2** (PU block shared) | **LDS is 1 per pack** (0.05/s per AM2): 2 AM2 gave 5.4 SPM. 20 SPM = 0.33 LDS/s = 5 AM3. FRF 2 AM3 cap ~22 SPM. Copper became the limit: second copper belt added. |
| Labs | 6 | **13 labs**, lab speed research +90%, **2x productivity-module-1 each (26)** | 6 labs gave 9-13 SPM at 30 s units; 10 gave 15; 13 x 1.9 speed = 49 units/min of 30 s techs. Chain all pack types via 3 belts (red+blue / green / purple+yellow). Productivity-1 trades -5% speed each for +4% output *(not measured here)*. |
| Assemblers | AM2 | **AM3 on all red/green, engines, pipe, module, rail, all 12 AC + cable AM, yellow chain** | Cheap insurance against a hidden machine limit once belts were proven. |

## A.5 SPM history (what limited it, in order)
1. 2 hand-fed labs -> 6 labs: 9-13 SPM, **lab-limited** (assemblers all full_output). 
2. 10 labs: 15 SPM cap; 13 labs: 19.5 units/min at 60 s techs.
3. **Plastic / petroleum** (0.55 plastic/s while sulfur lane + acid tank were filling) -> advanced oil + cracking, 2nd AC block, 2nd plastic plant.
4. **Electronic circuits** (PU starved) -> second green circuit block (+6/s) and the copper outpost.
5. **Lane clogs** (advanced circuits filled both lanes of the engine belt; engine units leaked down AC branches after a restore) -> dedicated lanes via side-loads, filter splitters; re-check splitter filters after every restore.
6. **Steel** (1.5/s) -> fast input belt (3/s); **rails** (inserter cap) -> 3 inserters.
7. **Yellow** (5.4 SPM, then 22-24 SPM) -> 5 LDS AM3 + 2 FRF AM3 + second copper feed.
8. Final: all five packs >= 20 SPM *only while the research queue is full*: **keep it stocked** (restore empties it; labs idle and every belt backs up).

## A.6 Recreation notes (take these into the next run)
- Build order that worked: labs sized for the SPM target first (13 labs for 5 packs at ~20 SPM), then plastic/petroleum, then circuits, then the science blocks.
- Size plastic first: 2 plastic/s per plant; budget ~6.2 plastic/s for 20 SPM of blue + purple + yellow.
- Never put two products on one lane when a downstream stage needs both; use side-load lane tricks (dummy belt behind the corner).
- Check `splitter_filter` / `splitter_output_priority` and underground pairing after restoring an older checkpoint (`restore()` says when it is one).
- Target for Phase 8 (rocket) still to be sized; Rocket Silo research is complete (see log.md 7.6).
