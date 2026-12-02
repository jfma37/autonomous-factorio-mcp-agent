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
- [ ] **5.2 Steel Furnace Upgrade:** Upgrade Iron, Copper, and Steel Stone Furnaces in-place to **Steel Furnaces** (15/s per 24-furnace column).
- [ ] **5.3 Green Circuit Block (6.0/s):** Build 2 blocks of `3 Copper Cable : 2 Electronic Circuit` Assembler 2s (6 Cable : 4 Green Circuit) -> route onto Main Bus.

## Phase 6: Oil Refining, Red Circuits & Blue Science (20 SPM)
- [ ] **6.1 Crude Oil Extraction:** Locate nearest Crude Oil wells, place 3-4 Pumpjacks, connect power poles, and pipe Crude Oil to the Oil Zone.
- [ ] **6.2 Advanced Oil & Sulfur Plant (`4 : 1 : 4`):** Build 4 Oil Refineries + 1 Heavy->Light Cracking + 4 Light->Petroleum Cracking + 1 Plastic + 1 Sulfur + 1 Sulfuric Acid Plant.
- [ ] **6.3 Red Circuit Block (1.75/s):** Build 1 Copper Cable Assembler + Plastic + Green Circuits feeding **14 Red Circuit Assemblers** -> route onto Main Bus.
- [ ] **6.4 Automated Blue Science (20 SPM):** Build 1 Pipe Assembler -> 5 Engine Unit Assemblers -> **6 Blue Science Assemblers** -> route to Labs.
- [ ] **6.5 Late-Game Research:** Research **Electric Engine -> Battery -> Robotics -> Productivity Module -> Rocket Silo**.

## Phase 7: Power Expansion & Purple / Yellow Science (20 SPM)
- [ ] **7.1 Double Steam Power to `1:20:40` (36 MW):** Add 10 Boilers + 20 Steam Engines (+9 Coal drills).
- [ ] **7.2 Stone Brick Line:** Place 4 Electric Drills on Stone -> 3 Steel Furnaces -> route Stone Bricks to Purple Science.
- [ ] **7.3 Automated Purple Science (20 SPM):** Build 1 Electric Furnace + 1 Productivity Module 1 + 1 Iron Stick + 1 Rail Assembler -> **4 Purple Science Assemblers**.
- [ ] **7.4 Blue Circuits & Batteries:** Build 2 Battery Plants + **6 Processing Unit (Blue Circuit) Assemblers**.
- [ ] **7.5 Automated Yellow Science (20 SPM):** Build 1 Electric Engine + 2 Flying Robot Frame + 2 Low Density Structure Assemblers -> **4 Yellow Science Assemblers**.
- [ ] **7.6 Lab Productivity Boost:** Insert `2x productivity-module-1` into all 6 Labs and complete **Rocket Silo** research.

## Phase 8: Rocket Silo & Launch
- [ ] **8.1 Rocket Fuel & Dedicated Rocket Parts:** Build 4 Rocket Fuel Assemblers + route excess LDS and Blue Circuits to Rocket Zone.
- [ ] **8.2 Rocket Silo & Productivity Modules:** Place **1 Rocket Silo**, power it, and insert **4x `productivity-module-3`**.
- [ ] **8.3 Satellite Assembly:** Build 1 Satellite Assembler -> insert Satellite into Rocket Silo.
- [ ] **8.4 Launch Rocket:** Verify 100% progress + Satellite loaded, call `launch_rocket()`, and commit final victory checkpoint!
