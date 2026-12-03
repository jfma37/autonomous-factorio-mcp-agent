# Factorio Log

World reset to empty after /mcp restart (2026-12-02). All earlier progress (0.2 - 4.1) was lost; restarting from 0.1. Same map seed: patch coordinates re-verified identical.

## 0.1 Resource & Water Scan (done)
Spawn/player at (0, 0). Nearest tiles re-verified with `nearest()` after the reset. Bounding boxes are carried over from the earlier scan of the same map.

| Resource | Nearest tile | Bounding box (x, y) | Tiles/amount |
|---|---|---|---|
| Iron | (-15.5, -50.5) | (-30.5..3.5, -79.5..-49.5) | 6.71M |
| Copper | (-28.5, -61.5) | (-43.5..-21.5, -83.5..-61.5) | 3.44M |
| Coal | (40.5, -82.5) | (34.5..52.5, -101.5..-82.5) | 2.79M |
| Stone | (60.5, -54.5) | (55.5..71.5, -69.5..-54.5) | 1.98M |
| Water | (-14.0, 34.0) | not measured (nearest water tile only) | - |
| Crude Oil | (-280.5, -313.5) | far away (~420 tiles) | - |

Notes:
- Iron and copper patches overlap/adjoin around x -30..-21, y -79..-61. Plan drill rows to avoid mixed output.
- Water is south (y=+34); ore is north (y -50..-100). ~85+ tiles between them, so power plant location needs thought.
- Coal is NE, stone is E.
- Lessons from the lost run (see git history of log.md for details): place_entity(Lab) raises but places; Far Reach reach ~10 tiles; splitters can hang the MCP server; place furnaces at integer centers.

## 0.2 Factory Zone Reservation (done)
Coordinates: x grows east, y grows south. Ore is NORTH (y<-49), water SOUTH (y=+34). Every zone below keeps >=6 tiles from every other zone. Do not build inside another task's zone. Run a pre-flight `get_entities` check before building.

**Layout concept:** ore patches (north) -> smelting columns (y -42..-8) -> Main Bus runs strictly SOUTH from y=0 -> all consumers on the EAST side of the bus only. Power sits west of the bus near the water.

| Zone | x_min..x_max | y_min..y_max | Notes |
|---|---|---|---|
| Iron mining | -31..4 | -80..-49 | on patch |
| Copper mining | -44..-21 | -84..-61 | on patch; overlaps iron bbox, so place rows carefully to avoid mixed ore |
| Coal mining | 34..53 | -102..-82 | on patch |
| Stone mining | 55..72 | -70..-54 | on patch (12 tiles from coal) |
| Iron smelting (24 furnaces) | -40..-28 | -42..-8 | column runs N->S, outputs at y=-8 |
| Copper smelting (24 furnaces) | -22..-10 | -42..-8 | 6 tiles from iron column |
| Steel smelting | 0..12 | -42..-8 | fed by dedicated iron belt; 6 tiles from copper column x=-10 -> -6 gap |
| Coal/stone feeder corridor | 16..30 | -100..-6 | belts from NE patches to bus/power |
| Main Bus | -8..14 | 0..130 | runs south; 2-tile gap every 4 belts |
| Power plant | -76..-20 | 20..70 | west of bus, around water (-14, 34); exact tiles need `nearest_buildable` since water extent is not measured |
| Oil refining | -140..-82 | -20..50 | west; closer to oil field at (-280, -313); long pipeline needed |
| Mall | 20..50 | 6..36 | east of bus |
| Green circuits / cables | 20..60 | 42..72 | east of bus |
| Science (red/green/blue/purple/yellow) + Labs | 20..100 | 78..130 | east of bus |
| Rocket silo | 20..80 | 138..180 | south end |

Open questions for later tasks:
- The water extent near (-14, 34) is unmeasured, so the power zone may need to shift. Re-verify at 2.1.
- Oil is ~420 tiles away, so 6.1 will need a long pipe or an outpost.
- 0.2 re-applied after world reset (2026-12-02); bus later relocated to x 24..30, consumers east of x=31 (see reference_log 3.3).
- **Save pitfall (2026-12-02):** `game.server_save` CRASHES the server while FLE is initialized ("Cannot serialise lua functions": FLE keeps functions in `storage`). The crash restarts the container from the latest save and FLE then needs `/mcp` reconnect (reconnect() is not enough). Use the stash helper (`scratchpad/save.py save <name>`) which moves functions out of `storage` for the save, then restores them. Lost ~15 min of 1.1 progress to this once.

## Infra notes (2026-12-02, session 2)
- **Autosave kills the server.** Factorio's autosave runs `level::on_save()`, which errors "Cannot serialise lua functions" (FLE keeps functions in `storage`), quits the server, and docker reloads an old autosave. Fixed by `autosave_interval: 0` in `config/server-settings.json`. Do NOT use `game.server_save`, `/server-save`, or autosave while FLE is up.
- **Checkpoints:** use the MCP `commit(tag_name=..., message=...)` tool (entity-level, does not crash). `restore(tag)` brings it back.
- After any container restart: run `/mcp` (reconnect() alone does not re-init FLE), then chart the area: RCON `/c game.forces.player.chart(game.surfaces[1], {{-120,-120},{120,120}}) game.speed=4`. Without charting, `nearest()` finds nothing.
- Position printed by `player_location` lags one call behind `move_to`. `harvest_resource` needs the player standing on/next to the tile (far-reach does not apply to harvesting).
- A burner drill drops ore on the ground at once; place the furnace BEFORE the drill, or pick up the ground item first.

## 1.1 Self-Fueling Coal Loop (done, rebuilt 2026-12-02)
- 4 Burner Drills, bounding box x 41..45, y -92..-88. Centers/facing: (42,-91) RIGHT -> (44,-91) DOWN -> (44,-89) LEFT -> (42,-89) UP.
- Verified: each holds 50 coal (200 total), all WAITING_FOR_SPACE_IN_DESTINATION (= closed loop working). Commit tag `1.1-coal-loop`.
- Temp: 1 burner drill (-12,-51) DOWN -> stone furnace (-11,-49), and a hand-fed furnace (-8,-49) on iron (bootstrap; part of 1.2).

## 1.2 Starter Iron, Copper & Stone (done, rebuilt 2026-12-02)
All burner, commit tag `1.2-starter-mines`. Verified: iron furnaces hold iron plates (58 in one), copper furnace holds 48 copper plates, stone chest full (800).
- **Iron:** 4 drills (-10,-60), (-8,-60), (-6,-60), (-4,-60) DOWN -> furnaces (-9,-58), (-7,-58), (-5,-58), (-3,-58). Bounding box x -11..-2, y -61..-57.
- **Copper:** 2 drills (-38,-70), (-36,-70) DOWN -> furnaces (-37,-68), (-35,-68). Bounding box x -39..-34, y -71..-67.
- **Stone:** drills (58,-60) RIGHT and (61,-61) LEFT -> WOODEN chest (59.5,-60.5). Bounding box x 57..62, y -62..-59.
- The bootstrap drill/furnaces from 1.1 were picked up and reused here (no leftovers on the iron patch except this row).
- **No auto-refuel:** every drill/furnace has ~5-10 coal; refill by `extract_item` from the 1.1 pinwheel (about 25 each, loop refills). `insert_item` occasionally leaves an entity unfueled: always verify status afterwards.
- Player near (59,-58). Inventory: coal 15, stone 10, iron plate 8, wood 3. Plates to collect from furnaces: iron ~58 each, copper ~48 each.

## 2.1 Steam Power Plant 1:10:20 (done, plant only; rebuilt 2026-12-02)
Commit tag `2.1-steam-plant`. Bounding box x -13..21, y 16..36. Verified: all 10 boilers FULL_OUTPUT (hold 7-8 coal), all 20 engines WORKING (steam 200 @165C).
- Offshore pump placed at (-12.5, 34.5) UP (it snapped from the requested (-11.5,35.5)); output (-12.5,33.5). Pipes: x=-12.5 from y=33.5 to 28.5, then y=28.5 x=-11.5..-9.5 into boiler 0's left connection (-9.5,28.5).
- 10 Boilers UP at y=28, x=-7.5+3k (k=0..9 -> -7.5..19.5), water chains boiler-to-boiler.
- **Improvement over the lost run:** engines are NOT contiguous. Bottom row (x, 24.5) (y 22..27), TOP row at (x, **18.5**) (y 16..21), with a pipe at (x, 21.5) joining each pair and **small poles at (x+1, 21.5) for k=0,2,4,6,8: (-6.5, -0.5, 5.5, 11.5, 17.5; 21.5)**. Each pole touches two engine columns, so ALL 20 engines (18 MW) are covered. These poles are not yet connected to any grid (2.2).
- **Still hand-fed:** boilers have no coal belt (the "8 electric drills on coal" part needs electric drills + poles; 3.x/automated coal supply). Boilers hold ~8 coal each; a loaded plant burns far more. Refuel by `extract_item` from the 1.1 pinwheel.
- Boiler fuel inserts failed silently twice (need re-check with get_entity). Reach is ~10 tiles: `move_to` within ~8 tiles before every place/insert.
- **Iron row grown to 9 burner pairs:** drills at x=-20..-4 step 2 (y=-60, DOWN), furnaces (x+1,-58). A 10th furnace at (-21,-58) has no drill (placement at (-22,-60) failed). Collected ~710 plates. Copper plates collected: ~170.
- Player near (-4, 14). Inventory: iron plate 279, copper plate 166, stone 300, pipe 8, 1 small pole, 0 coal.

## Far-reach fix (2026-12-02)
The far-reach mod only sets bonuses on connected `player` objects; FLE's agent is a script-spawned `character`, so it had vanilla reach (build/reach 10, resource 2.7) and `move_to` was needed before every action. Fix, applied over RCON (Option: not persistent, redo after every container restart, together with the chart):
`/c local f=game.forces.player f.character_build_distance_bonus=5000 f.character_reach_distance_bonus=5000 f.character_resource_reach_distance_bonus=5000`
Verified from ~75-100 tiles away: `get_entity`, `extract_item`, `insert_item`, `place_entity`, `pickup_entity` and `harvest_resource` all work without `move_to`. Walking is now only needed to carry items (not to act). Item-pickup bonus stays 0.

## 2.2 Power Grid Backbone (done, rebuilt 2026-12-02)
Commit tag `2.2-power-backbone`. Small poles only. Verified over RCON: all 36 poles + all 20 steam engines are on electric network 1.
- **Plant -> iron trunk:** (-10.5,17.5), then x=-8.5, y=10.5, 3.5, -3.5, -10.5, ..., -52.5 (every 7). Runs in the 6-tile gap between copper smelting (x<=-10) and steel (x>=0). y offsets chosen to avoid the bus belts at y=-6.5/-7.5. Linked to the plant by the gap-row poles (-6.5,21.5)...
- **East trunk:** y=-52.5, x=-1.5, 5.5, 12.5, 19.5, 26.5, 33.5, 40.5, 47.5.
- **Stone branch:** (54.5,-54.5), (56.5,-58.5).
- **Coal branch:** x=40.5, y=-59.5, -66.5, -73.5, -80.5, -87.5 (next to the pinwheel at x 41..45).
- **Copper branch:** y=-52.5 at x=-15.5, -21.5, -27.5, then (-27.5,-59.5), (-30.5,-65.5). x=-21.5 (not -22.5) so it does not collide with the future iron belt on x=-22.5.
- Used 36 poles; ~10 left, wood ~30, copper plates ~160. Mining arrays (3.x) need their own poles on each patch.

## 2.3 Starter Research Lab (done, rebuilt 2026-12-02)
Commit tag `2.3-labs`. Verified: Automation, Logistics, Steel Processing, Electronics all report "already researched" (Electronics was pre-researched).
- 2 Labs at (-13.5, 20.5) and (-13.5, 24.5), west of the steam plant, powered by pole (-11.5, 22.5) (links to (-10.5,17.5)). Temporary home outside the science zone: labs are 3x3 and can be picked up and moved (4.1 moves them).
- Hand-crafted ~140 red packs total. Lab quirks as before: `place_entity(Lab)` raised nothing this time; empty labs fail `get_entity`, so build the Lab object manually to `insert_item` (works).
- `craft_item(Lab, 2)` failed once with "missing ingredients - iron-gear-wheel x4": craft the gears/circuits/belts first, then the lab.
- `get_research_progress` returns the list of REMAINING pack costs (`[]` = finished). `set_research` on an already-finished tech raises "already researched". Calling `set_research` on another tech switches research mid-way: do one tech at a time.
- Collected ~1000 iron + 170 copper plates remotely (far-reach fix) from the burner rows and refueled them. Remaining inventory: iron plate 893, copper 115, stone 300, wood 28, coal 32, small poles 9, belts 8, circuits 20.

## 3.1 Iron Mining & Smelting (done 2026-12-02)
Researched electric-mining-drill (25 red packs). Commit tag `3.1-iron-smelting`.
- **Mining:** 30 Electric Drills, all WORKING. Row A belt y=-65.5 (x 2.5 -> -21.5, flows W, sideloads onto trunk), drills at y=-67.5 (DOWN) and -63.5 (UP), x=-18.5+3k (k=0..7). Row B belt y=-73.5 (x -0.5 -> -22.5), drills y=-75.5 (DOWN) and -71.5 (UP), x=-18.5+3k (k=0..6). Bbox x -20..4, y -77..-62. Poles at y=-61.5/-69.5/-77.5, x=-17.5+6k, plus (-23.5,-61.5/-68.5/-75.5).
- **Ore trunk:** x=-22.5 from y=-73.5 south to -44.5, then west along y=-44.5 to x=-34.5, then south to y=-17.5. (Removed burner drill at (-22,-60) for the trunk; its furnace (-21,-58) is idle.)
- **Smelter (24 stone furnaces):** bbox x -40..-29, y -42..-16. Ore belt x=-34.5. Left furnaces x=-37, right x=-32, centers y=-39+2k (k=0..11). Input inserters x=-35.5/-33.5, output inserters x=-38.5/-30.5.
- **Outputs (plates):** belts x=-39.5 and x=-29.5, flowing DOWN from y=-39.5, currently ending at y=-16.5 (input for 3.3 bus trunk; extend from there).
- Power link: (-25.5,-47.5) -> (-30.5,-43.5) -> column poles.
- **Hand-fed still:** furnaces hold 8 coal each (~6 min); boilers 20 coal each. 3.3 must add a coal lane. Trees at (-37.19,-40.81) can't be removed (harvest gives wood but tree stays); the column was shifted to start at y=-39.
- Limits: 24 stone furnaces = 7.5 plates/s (ore belt carries up to 15/s; steel upgrade in 5.2 doubles it).

## 3.2 Copper Mining & Smelting (done 2026-12-02)
Commit tag `3.2-copper-smelting`.
- **Mining:** 29 Electric Drills (one short of 30; (-41.5,-63.5) refused placement), all WORKING. Belts flow EAST at y=-65.5, -73.5, -81.5 (x -42.5 -> -25.5) and sideload onto trunk x=-24.5 (flows S). Drills x=-41.5+3k (k=0..5): y=-67.5 DOWN, -63.5 UP (k=1..5), -75.5 DOWN, -71.5 UP, and row C y=-79.5 UP (k=0..4). Bbox x -43..-25, y -81..-62. Poles x=-39.5+6k at y=-61.5/-69.5/-77.5, linked to the iron drill poles at x=-23.5. Removed the old burner copper drills/furnaces and pole (-30.5,-65.5).
- **Trunk:** x=-24.5 from y=-81.5 south, UNDERGROUND under the iron ore belt (entrance (-24.5,-45.5), exit (-24.5,-43.5)), then y=-42.5 east to x=-16.5, then south on x=-16.5 to y=-17.5.
- **Smelter (24 stone furnaces):** bbox x -22..-11, y -42..-16. Furnaces x=-19 (left) and x=-14 (right), centers y=-39+2k. Inserters x=-20.5/-17.5 and -15.5/-12.5.
- **Outputs (copper plates):** belts x=-21.5 and x=-11.5, flowing DOWN from y=-39.5, ending at y=-16.5. With iron outputs (x=-39.5, -29.5) these are the 4 feeds for 3.3.
- Furnaces hand-fueled (8 coal each); boilers hand-fed. Bootstrap: 100 copper ore hand-mined and hand-smelted to craft the inserters.

## 3.3 Main Bus Trunk (done 2026-12-02)
Commit tag `3.3-main-bus`. **Bus relocated per the earlier run's design: corridor x 24..30, y -9..27, flowing SOUTH; consumers go EAST of x=31** (the 0.2 bus zone x -8..14 collides with the steam plant x -13..21, y 16..36).
- **Bus belts (W->E), each ends open at (x, 26.5):** x=24.5 IRON (both lanes), x=25.5 COPPER (both lanes), x=26.5 COAL (one lane), x=27.5 RESERVED, x=28.5..29.5 gap. Deviation: a full belt each instead of lane-sharing (copper+coal would need a crossing).
- **Iron feed:** left smelter belt x=-39.5 -> y=-13.5 east -> side-loads (-29.5,-13.5); x=-29.5 south to y=-7.5, y=-6.5 east to x=23.5, then x=24.5 south.
- **Copper feed:** x=-21.5 -> y=-13.5 east -> side-loads (-11.5,-13.5); x=-11.5 south to y=-8.5, y=-7.5 east to x=24.5, then x=25.5 south.
- **Coal:** 3 electric drills at (38.5, -96.5/-93.5/-90.5) LEFT (a tree blocks (38.5,-99.5)), poles (40.5,-94.5/-100.5). Belt x=36.5 south from y=-99.5 to -8.5, west along y=-8.5 to x=27.5, south on x=26.5. About 1.5 coal/s.
- Verified at y=25.5: iron plates on both lanes, copper on both lanes, coal on one lane; only one item per belt.
- Not done (not in 3.3): furnaces and boilers are still hand-fueled; plant belt y=30.5 crosses below the bus end (extend with undergrounds, enter y=29.5/exit y=31.5).

## 4.1 Automated Red Science (done 2026-12-02, target 20 SPM)
Commit tag `4.1-red-science` (hash 39f8a915). Bbox x 31..45, y -13..29, east of the bus. Verified over RCON: the 75 red packs for `logistic-science-pack` were consumed by the new labs and the tech finished, so the whole chain works.
- **Deviation:** Assembling Machine 1 (AM2 needs Automation 2, which needs green science). 4 red AM1 = 4 x 6 SPM = **24 SPM** (3 would be only 18). Swap to AM2 (3 reds = 27 SPM) after 4.2/4.3.
- **Bus tap:** the bus coal end tile (26.5,26.5) was removed. Iron: (24.5,27.5) -> y=28.5 east -> (33.5,28.5) north -> side-loads M at (33.5,26.5) from the south. Copper: (25.5,27.5) east y=27.5 -> (31.5,27.5) north -> (31.5,25.5) east -> (33.5,25.5) south, side-loads M from the north. Dummy belt (32.5,26.5).
- **Mixed belt M** (iron one lane, copper the other): (33.5,26.5) east, then x=34.5 north from y=26.5 to 5.5 (ends at (34.5,5.5)).
- **Assemblers (AM1, x=37.5):** Red at y=6.5, 14.5, 18.5, 26.5; Gear at y=10.5 and 22.5. Gear 10.5 feeds reds 6.5 (inserter (37.5,8.5) UP) and 14.5 ((37.5,12.5) DOWN); gear 22.5 feeds reds 18.5 ((37.5,20.5) UP) and 26.5 ((37.5,24.5) DOWN). Input inserters (35.5,y) from M; red output inserters (39.5, 6.5/14.5/18.5/26.5).
- **Pack belt:** x=40.5 from y=27.5 flowing NORTH to y=-12.5. **Labs (6):** x=43.5, y=3.5, 0.5, -2.5, -5.5, -8.5, -11.5, each fed by an inserter at (41.5,y).
- **Poles:** (22.5,21.5) joins the plant pole (17.5,21.5) to (23.5,16.5) and (30.5,16.5); then x=35.5 y=8.5..24.5 step 4, x=39.5 y=8.5/12.5/16.5/22.5/24.5, and (41.5,2.5/-3.5/-9.5).
- Green science (4.2) can tap M (iron + copper are both on it). Spare space for it: x 46..60.
- **Infra lessons (hard):** (1) A timeout in `execute()` leaves FLE in a broken state (output is only `player`); `/mcp` then re-inits and the real game world is WIPED to empty. Recover with `restore(<commit hash>)` (the tag name once restored the wrong commit, so use the hash) and then re-apply far-reach over RCON. (2) Keep calls short: set recipes, place labs, and `sleep` in separate small calls; a `sleep` combined with `get_entities` timed out. (3) Git Bash rewrites a leading `/c` into a path: use `MSYS_NO_PATHCONV=1` for RCON. RCON is on host port 27000. (4) After `restore`, reach is reset: redo the RCON line.

## 4.2 Automated Green Science (done 2026-12-02, target 20 SPM)
Commit tags `4.2-green-science` (9778ef39, built) and `4.2-green-science-v` (verified). Bbox x 34..62, y -42..-14 plus pack belt x=46.5 (y -14.5..4.5). Verified: `automation-2` research consumed both red and green packs.
- **Deviation:** 4 science assemblers (AM1, 12 s per pack = 5 SPM each = **20 SPM**) instead of 3, because AM2 is not researched yet (automation-2 is now in research). 3 AM1 would be 15 SPM.
- **M2 (iron lane + copper lane)** is the continuation of M: x=34.5 north from y=4.5, underground (34.5,-7.5)->(34.5,-9.5) under the coal belt y=-8.5, (34.5,-10.5) east, underground (35.5,-10.5)->(37.5,-10.5) under coal belt x=36.5, x=38.5 north to y=-41.5, east along y=-41.5 to x=50.5, south along x=50.5 to y=-25.5 (end).
- **West column x=41.5 (inputs from M2 via inserters x=39.5):** Cable y=-37.5, Circuit y=-33.5, Inserter y=-29.5, Gear y=-25.5. Chain inserters (41.5,-35.5) DOWN, (41.5,-31.5) DOWN, (41.5,-27.5) UP. Inserter output (43.5,-29.5) -> feed belt F.
- **East column x=47.5 (inputs from M2 via inserters x=49.5):** Gear y=-29.5, Belt y=-25.5, chain (47.5,-27.5) DOWN, Belt output (45.5,-25.5) onto F. Using opposite sides puts inserters on one lane of F and belts on the other, so the mixed feed belt cannot clog.
- **F:** x=44.5 from y=-29.5 south to -21.5, then east along y=-20.5 to x=61.5.
- **Science assemblers (Logistic science) at (47.5/51.5/55.5/59.5, -17.5):** input inserters (x,-19.5) from F, output inserters (x,-15.5) onto the green pack belt y=-14.5 flowing WEST to x=47.5, then (46.5,-14.5) south along x=46.5 to y=4.5. Labs take green via inserters (45.5, 3.5/0.5/-2.5/-5.5/-8.5/-11.5) (labs get red from the west belt x=40.5).
- Poles: (41.5,-15.5), (41.5,-22.5), (45.5,-15.5), (49.5/53.5/57.5/..., -19.5/-15.5), (39.5,-27.5/-31.5/-35.5), (43.5,-31.5), (45.5,-27.5), (49.5,-27.5), (45.5,-3.5/-9.5).
- **Fuel is still manual (important):** after a restore the furnaces/boilers are empty. I refueled with ~7 coal per furnace and 10 per boiler. A coal feed for furnaces and boilers is still missing (needed soon).
- **Infra:** after a timeout the patched FLE auto-reconnect creates an agent with an EMPTY inventory at (0,0); the old character at the previous position still holds the items and can be used over RCON (`find_entities_filtered{name="character"}[1]`). Do not run two RCON commands in parallel (ClientBusy).

## Automatic fuel (extra task, done 2026-12-02)
Commit tags `fuel-auto-built` (01cd11a1) and `fuel-auto` (verified: all 48 furnaces hold 5-7+ coal and work, all 10 boilers sit at 5 coal and are kept full by inserters).
- **Coal mine:** now 5 electric drills on belt x=36.5: E side x=38.5 at y=-96.5/-93.5/-90.5/-87.5/-84.5 (LEFT), about 2.5 coal/s. West side (x=34.5) and (38.5,-99.5/-81.5) are blocked by trees that cannot be removed. Poles (36.5,-101.5), (32.5,-95.5), (32.5,-89.5) were placed but are unneeded. Drills are WAITING_FOR_SPACE (supply exceeds demand). If power is expanded to 36 MW (7.1), add drills.
- **Boilers:** the bus coal lane (x=26.5) now continues: underground (26.5,26.5)->(26.5,29.5) under the iron/copper rows y=27.5/28.5, then belt y=30.5 west from x=26.5 to x=-8.5. 10 inserters at (x,29.5), x=-7.5+3k (UP into the boilers). Poles (22.5,27.5), (22.5,29.5), then (18.5/12.5/6.5/0.5/-5.5, 29.5).
- **Furnaces:** two inserters (35.5,-46.5/-47.5) tap the coal belt x=36.5 onto belt y=-46.5 (flows WEST, x=34.5 -> -20.5). Underground (-21.5,-46.5)->(-25.5,-46.5) crosses the ore trunks x=-22.5/-24.5, then west to x=-36.5, south, and east along y=-44.5 to side-load the iron column head (-34.5,-44.5) from the WEST (ore is side-loaded from the east, with a dummy belt at (-34.5,-45.5)). Each column belt now carries ore on one lane and coal on the other (max 7.5 ore/s = what 24 stone furnaces use).
- **Copper column:** inserter (-14.5,-45.5) taps y=-46.5 down to a belt (-14.5,-44.5..-42.5) -> west to (-15.5,-42.5) side-loading the head (-16.5,-42.5) from the EAST; dummy belt (-16.5,-43.5). Ore side-loads from the west.
- **Poles:** (35.5,-45.5), (-15.5,-45.5).
- **Restore bug found:** `restore` re-creates underground belt exits as INPUT, which broke the copper trunk exit (-24.5,-43.5) (copper ore backed up, copper furnaces idle). Fixed by replacing it (place facing UP, then rotate DOWN). After every restore check undergrounds: both ends must be paired (`neighbours ~= nil` over RCON). RCON direction convention: both input and output have the flow direction (0=N, 4=E, 8=S, 12=W).
- Old ore on both lanes of the iron column had to be cleared once over RCON so coal could enter.
- **Character recovery:** after the timeout the old character held all items; FLE re-attached on the next reconnect (inventory fully visible again: iron 156, copper 2079, etc.). No manual transfer was needed.

## 4.3 Capped Starter Mall (done 2026-12-02)
Commit tags `4.3-mall-built` (842f6efa) and `4.3-mall` (verified). Bbox x 64..79, y -22..7 (east of the green block). Verified over RCON: all 8 target items are in their chests (belts 200, undergrounds 100, splitters 100, inserters 100, fast inserters 37, pipes 200, AM2 9, medium poles 9). Researched fast-inserter and electric-energy-distribution-1 for it.
- **Feed:** M2 was extended from its old end (50.5,-25.5): (50.5,-24.5/-23.5) down, y=-22.5 east to x=69.5, then **A** = x=70.5 south (y -22.5..6.5), iron + copper lanes. **B** = x=71.5 south (y -19.5..6.5): gears on one lane, circuits on the other.
- **Rows (centers y = -19.5+4k, k=0..6), West column x=67.5 (inputs from A at x=69.5):** Gear (feeds B with a long inserter), Underground, Belt, Splitter, Inserter, Fast Inserter, Pipe. **East column x=74.5:** Cable, Circuit (puts circuits onto B), Assembler-1, Assembler-2, Iron Stick, Medium Pole, Cable (2nd, for the pole). Vertical chain inserters between neighbours at (x, y+2): Belt feeds Underground (up) and Splitter (down); Inserter feeds Fast Inserter; Cable -> Circuit; AM1 -> AM2; Stick and Cable2 -> Medium Pole. Long-handed inserters reach B (west side) or A (east side) from the far side.
- **Chests (wooden, capped to 2 slots via `set_bar(3)` over RCON):** west x=64.5 at y=-15.5 (UG), -11.5 (belt), -7.5 (splitter), -3.5 (inserter), 0.5 (fast inserter), 4.5 (pipe); east x=77.5 at y=-6.5 (AM2 out), 1.5 (medium pole out). **Steel input chests** (uncapped): (77.5,-8.5) for AM2, (77.5,-0.5) for medium poles.
- **STEEL IS MANUAL until 5.1:** AM2 and medium poles each need 2 steel. I smelted 40 steel in 2 stone furnaces at (82,-12) and (85,-12) (hand-fed iron + coal) and split it between the steel chests. It was used up (9 AM2 and 9 poles made). Refill the steel chests (or connect 5.1 steel) to keep these two running.
- Splitters were only CRAFTED (never placed), so the splitter hang is not triggered.
- Mistake fixed: the east outer inserters/chests were one tile too far out (assembler edge is x=76); moved to inserter x=76.5, chest x=77.5.
- Poles at (69.5/72.5, y), (65.5, y+1), (77.5, y+1), (61.5,-19.5) link to the green block pole (57.5,-19.5); extra (76.5,-5.5), (77.5,2.5).
- The mall sits last on M2, so it only gets iron/copper left over by science. Everything saturates and stops once the chests are full.
- Tip: researching waits are slow; `game.speed=10` over RCON plus a Python poll loop (not `sleep`) is a good way to wait. Reset to 4.

## 4.4 Core Mid-Game Research (PARTIAL, blocked, 2026-12-02)
Researched: advanced-material-processing, engine, fluid-handling, oil-gathering (needed by oil-processing).
**Blocker:** in this Factorio 2.0 `oil-processing` is a TRIGGER tech (`mine-entity crude-oil`, 1 unit, no packs). It completes only when crude oil is actually mined by a pumpjack. Everything after it is locked behind it: plastics and sulfur-processing (prereq oil-processing), `advanced-circuit` (this is "Advanced Electronics"; prereq plastics). `advanced-oil-processing` additionally needs the `chemical-science-pack` tech (prereqs advanced-circuit and sulfur-processing), which needs BLUE science (6.4 territory). So the sequence cannot finish before a pumpjack runs on oil (6.1).
- Crude oil is at about (-280.5,-313.5) (~420 tiles away); pumpjack recipe is unlocked by oil-gathering (done). It needs 5 steel, 10 gears, 5 circuits, 10 pipes and power.
- Option to unblock now: place ONE pumpjack on the oil (far-reach 5000, no walking needed) with a ~56-pole small-pole line from the grid (about 56 poles, cheap). That completes oil-processing, then plastics, sulfur, advanced-circuit can be researched (about 550 red+green units), leaving only advanced-oil-processing for after blue science. Not done: it is part of 6.1.
- Research tip: `game.forces.player.add_research("name")` over RCON queues techs; `game.speed=10` plus a Python poll loop finishes 300 units in about 2 min. Reset the speed to 4 after.

## 4.4 update (2026-12-03): oil unblocked, 7 of 8 researched
Commit tag `4.4-pumpjacks`.
- **Oil wells:** only 2 exist in the generated area (chunks force-generated within about 140 tiles): (-280.5,-313.5) and (-286.5,-328.5), 300000 each (infinite mod). Pumpjack on each, both WORKING (their output has no pipe yet, so they just fill up; 6.1 adds pipes).
- **Power line (49 small poles):** from the copper mining pole (-39.5,-77.5) diagonally (5 tiles per step) to (-275.5,-311.5), then (-278.5,-311.5), (-281.5,-317.5), (-283.5,-323.5), (-284.5,-326.5). Verified: same electric network id at both ends. The planner (RCON Lua, `can_place_entity` search) found a clear path with no water or tree trouble.
- Steel for the pumpjacks (10) came from hand-smelting in the mall's 2 stone furnaces at (82,-12)/(85,-12); about 14 steel left in the character inventory.
- **Researched:** advanced-material-processing, fluid-handling, oil-gathering, oil-processing (completed by the pumpjacks), sulfur-processing, engine, plastics, advanced-circuit ("Advanced Electronics"), and chemical-science-pack (extra, prerequisite).
- **Still open:** `advanced-oil-processing` costs 75 red + green + CHEMICAL (blue) science, which cannot be made until the oil, red-circuit and blue-science chain (6.x) exists. Research it as soon as blue packs exist.

## 5.1 Steel Smelting Line (done 2026-12-03)
Commit tags `5.1-steel-built` (0753053e) and `5.1-steel` (verified). Verified over RCON: 17+ of 24 furnaces working, coal 5 per furnace, steel plates on BOTH lanes of the bus steel belt down to y=20.5, all 4 new underground pairs paired.
- **Deviation (location):** the planned zone x 0..12, y -42..-8 cannot take the feed, so the column is HORIZONTAL south of the bus rows: bbox x -6..24, y -4..7. 24 stone furnaces (12 per row), centers x=-4+2k (k=0..11), N row y=-1, S row y=4.
- **Dedicated iron feed:** the LEFT iron smelter output belt (x=-39.5, 12 furnaces = about 3.75 plates/s) no longer merges into the bus. It runs south on x=-39.5 to y=0.5, then east along y=1.5 to x=18.5 (the column input belt, plates on its south lane). The bus now gets iron only from the right output (x=-29.5), 3.75/s (the bus iron belt was still full when checked; watch science iron). Removed the old merge belts at y=-13.5, x -38.5..-30.5.
- **Coal for the furnaces:** inserter (-7.5,-45.5) taps the furnace coal belt y=-46.5, belt x=-7.5 south (y -44.5..-9.5), underground (-7.5,-8.5)->(-7.5,-5.5) under the iron/copper bus rows (y=-7.5/-6.5), belt to (-7.5,0.5), which side-loads (-7.5,1.5) from the north (coal on the north lane, plates on the south lane).
- **Inserters:** x=-4.5+2k, in-rows y=0.5 (N, UP) and y=2.5 (S, DOWN), out-rows y=-2.5 (UP) and y=5.5 (DOWN). Poles (-3.5+4k, 0.5/-2.5/5.5), k=0..5, linked to the trunk pole (-8.5,3.5).
- **Steel output:** N out belt y=-3.5 east (x -4.5..22.5); S out belt y=6.5 east to x=19.5, then north on x=20.5 and side-loads (20.5,-3.5). Underground (23.5,-3.5)->(27.5,-3.5) crosses the bus belts x=24.5/25.5/26.5, then (28.5,-3.5) DOWN, (28.5,-2.5) LEFT, and the **steel bus belt x=27.5** (the reserved 4th bus belt) flows south from y=-2.5 to y=26.5 (open end, it buffers).
- **Throughput:** stone furnace = 0.0625 steel/s, so 24 = 1.5 steel/s needing 7.5 plates/s; with only 3.75 plates/s fed, about 0.75 steel/s now. After 5.2 (steel furnaces, speed x2) and more iron, it scales up. The 2.8 steel/s target needs about 14 plates/s of dedicated iron.
- **Mall steel:** the mall's AM2/medium-pole steel chests (77.5,-8.5) and (77.5,-0.5) are still hand-filled; the steel bus belt at (27.5,26.5) is far from them (consider a feed later).
- Note: `get_entities(position=(0,0), radius=28)` errored (code 8077) around the plant; use RCON for scans there.

## Throughput fix: second iron column (extra task, 2026-12-03)
Commit tags `ironB-built` (000c8fde) and `ironB` (verified). Measured first: every ore belt and drill was backed up (30 iron drills + 29 copper drills WAITING_FOR_SPACE, coal drills too) = ore was NOT the limit; iron-plate smelting was: 24 stone furnaces = 7.5 plates/s, and the new steel column got only half of that (9 of 24 steel furnaces idle).
- **Iron column B (24 stone furnaces), bbox x -1..10, y -46..-13:** same design as column A shifted +39 in x. Ore belt x=4.5, furnaces x=2 and x=7 (y=-39+2k), inserters x=0.5/3.5/5.5/8.5, out belts x=-0.5 and x=9.5, poles (0.5/8.5, -38.5+4k) and (3.5,y). Ore head: ore side-loads (4.5,-41.5) from the east via (6.5,-41.5),(5.5,-41.5); coal side-loads from the west via (2.5,-41.5),(3.5,-41.5); dummy belt (4.5,-42.5). Coal: inserter (2.5,-45.5) taps the coal belt y=-46.5; pole (3.5,-45.5).
- **Ore for B = drill row A (16 drills, about 8 ore/s):** row A belt y=-65.5 was REVERSED to flow EAST (x -20.5..5.5), (6.5,-65.5) DOWN, south on x=6.5 to y=-48.5, underground (6.5,-47.5)->(6.5,-45.5) under the coal belt y=-46.5, then x=6.5 to y=-42.5. Column A is now fed only by row B (14 drills, about 7 ore/s), via the old trunk x=-22.5.
- **B plates -> steel column (dedicated, 7.5 plates/s):** left out belt merges east along y=-13.5 into x=9.5 (both lanes), south on x=9.5, underground (9.5,-8.5)->(9.5,-5.5) under the bus rows, then west along y=-4.5 to x=-5.5, underground (-6.5,-4.5)->(-8.5,-4.5) under the coal belt x=-7.5, x=-9.5 south to y=0.5, which side-loads the steel input belt head (-9.5,1.5) from the NORTH (plates on the north lane). Dummy belt (-10.5,1.5).
- **Steel coal moved to the south lane:** coal belt x=-7.5 now goes underground (-7.5,0.5)->(-7.5,2.5) under the input belt, (-7.5,3.5) east, (-6.5,3.5)/(-6.5,2.5) up and side-loads (-6.5,1.5) from the SOUTH. Old coal on both lanes had to be cleared once with RCON (187 coal) so plates could enter.
- **Column A restored to the bus:** the x=-39.5 detour to the steel column was removed (belts y=1.5 x -39.5..-11.5 and x=-39.5 y -12.5..0.5 picked up) and the original merge y=-13.5 (x -39.5..-30.5) re-placed. Bus iron is back to column A's full 7.5/s.
- **Result (verified over RCON):** column B 24/24 working with coal; steel column belt shows plates on the north lane and coal on the south lane all the way to the tail (belt saturated); steel furnaces 11 working + 13 full_output (steel bus belt full = no demand). Bus belts for iron, copper, coal and steel are full. All 6 new underground pairs are paired.
- **Honest limits:** (1) A column's output per lane is 3.75/s (7.5/s total), so the BUS iron/copper belts are full only because nothing consumes them yet; their real flow capacity is 7.5/s, half a yellow belt. Reaching 15/s per belt needs steel furnaces (5.2) AND an ore feed of 15 ore/s on two lanes, which conflicts with the coal lane. Candidate fix: move fuel off the ore belt (e.g. coal mixed into a looped ore belt) or electric furnaces later. (2) Copper is a single 7.5/s column (29 drills mine 14.5/s); a copper column B can be built the same way if copper demand rises (green circuits). (3) Coal: 5 drills = 2.5/s is enough now but the taps (now 4: 2 smelter heads, steel, B) plus boilers need more drills when load grows (trees block most spots).
- Old burner rows (iron row at y=-58) have unfueled furnaces on purpose; they are obsolete.

## 5.2 Steel Furnace Upgrade (done 2026-12-03)
Commit tag `5.2-steel-furnaces`. All 96 furnaces (iron A x=-37/-32, iron B x=2/7, copper x=-19/-14, steel column y=-1/4) were swapped in place (pickup stone, place steel furnace) with no inserter or belt changes; none are stone anymore. Cost: 96 x (6 steel + 10 stone bricks).
- **Stone brick line (new, bbox x 62..76, y -69..-56):** 3 electric drills (63.5/67.5/71.5, -66.5, DOWN) drop stone straight into stone furnaces (64/68/72, -64), inserters (x,-62.5) into wooden chests (x,-61.5). Poles (62.5,-62.5), (65.5,-64.5), (69.5,-64.5). Furnaces were hand-fueled with 40-ish coal (about 15 min of game time). 4 extra hand-fed brick furnaces at (66/69/72/75,-58). This is the start of 7.2's stone line (7.2 can reuse/extend it).
- **Steel stock:** about 2200 steel parked in steel chest (87.5,-20.5); other storage chests at (84.5,-20.5) (copper plate 1728), (85.5,-20.5) (iron ore 200), (86.5,-20.5) (wood 178). They were created with `create_entity` over RCON to free the character inventory (the 80-slot inventory had filled up and about 540 bricks were lost when moving them: ALWAYS check `inv.insert` return values before removing items).
- **Measured result:** furnace capacity doubled (steel furnace = 0.625 ore/s, 24 = 15/s) but real output is limited by ore: iron A fed 7 ore/s by drill row B (all 24 "full_output" because plates back up), iron B fed 8 ore/s (only 12 of 24 working, no_ingredients on the rest), copper 24 full_output, steel column 11 working/13 starved. Reason: each column's ORE LANE is one lane (7.5/s max) because the other lane carries coal, and iron has only 15 ore/s of drills for two columns.
- **To really get 15 plates/s per column (follow-up, not done):** (1) put ore on BOTH lanes and fuel the furnaces from an outer coal belt with long-handed inserters at the free tile next to each output inserter (pick over the output belt: coal belt at x_out-1 / x_out+1, long inserter drops 2 tiles into the furnace), (2) add iron drills (about 30 more, pro_ratios says 37 for 18.5/s), copper's 29 drills (14.5/s) already suit one column. Steel column also needs 15 plates/s fed for 3 steel/s.

## Ore throughput fix: dual-lane ore + outer coal (extra task, 2026-12-03)
Commit tags `cu-outer-coal`, `ironA-outer-coal`, `ironA-outer-coal-fixed`, `ironA-dual`, `ironB-patch2`, `ore-saturated` (latest). **Measured plate output with the outputs drained (RCON, 327 game seconds): iron A 12.7/s, iron B 13.5/s, copper 14.6/s** (target 15/s). All three columns now have ore on BOTH lanes of the column belt through the tail.
- **New fuel design:** coal no longer rides on the ore belt. Each furnace gets coal from an OUTER coal belt through a long-handed inserter on the free tile beside its output inserter (picks 2 tiles over the output belt, drops 2 tiles into the furnace). Outer coal belts (flow south, y -44.5..-16.5): iron A x=-40.5 and x=-28.5, copper x=-22.5 and x=-10.5, iron B x=-1.5 and x=10.5. Taps: inserters at (x,-45.5) over the coal row y=-46.5 (iron A left is the row extended west to x=-40.5; copper left is fed by tap (-19.5,-45.5) -> underground (-19.5,-43.5)->(-19.5,-41.5) -> y=-40.5 west -> x=-22.5; iron A right via tap (-28.5,-45.5), the ore row y=-44.5 now goes underground (-27.5,-44.5)->(-29.5,-44.5) under it). 144 long inserters. The old outer SMALL poles were replaced by MEDIUM poles (x=-41.5/-27.5 for A, -23.5/-9.5 for copper, -2.5/11.5 for B, y=-37.5/-30.5/-23.5/-16.5) because every outer tile is now an inserter.
- **Ore feeders (each column head sideloads two feeders, one per lane, 7.5/s each):**
  - **Iron A:** east feeder = trunk x=-22.5 -> y=-44.5 (drill row B, 14 drills); west feeder = NEW drill row D: 14 drills at x=-20.5+3k (k=0..6), y=-59.5 (DOWN) and -55.5 (UP), belt y=-57.5 flowing west x=-2.5..-20.5, underground (-21.5,-57.5)->(-25.5,-57.5) under both iron/copper trunks, west to x=-36.5, south, underground (-36.5,-49.5)->(-36.5,-45.5) under the copper second trunk y=-48.5 and the coal row, then (-36.5,-44.5)->(-35.5,-44.5) into the head from the west. Old burner rows removed. Existing poles at y=-61.5 and y=-52.5 already power row D.
  - **Copper:** first trunk x=-24.5 (rows A and C, about 8.5/s) -> west sideload; SECOND trunk: copper row B belt (y=-73.5) was reversed to flow WEST to x=-44.5, south along x=-44.5 to y=-48.5, east along y=-48.5 (underground (-25.5,-48.5)->(-21.5,-48.5) under both trunks) to x=-14.5, south, underground (-14.5,-47.5)->(-14.5,-45.5) under the coal row, then (-14.5,-44.5..-42.5), (-15.5,-42.5) into the head from the east.
  - **Iron B:** east feeder = drill row A (16 drills, belt reversed earlier); west feeder = NEW iron patch 2: **iron patch at x 105..123, y -135..-115** (found by scanning; the other big patches are the copper/iron/coal near the base and an iron patch at x -224..-193, y -244..-211). 19 drills in two rows: belts y=-129.5 and y=-121.5 (flow west to x=104.5), drills x=107.5+3k (k=0..4) at y=-131.5/-127.5 and -123.5/-119.5 (one spot (119.5,-127.5) was a rock). Collector x=104.5 south to y=-76.5, west along y=-75.5 to x=8.5 (underground (37.5,-75.5)->(35.5,-75.5) under the coal belt x=36.5), south on x=8.5 to y=-49.5, west with underground (7.5,-49.5)->(5.5,-49.5) under the row-A line x=6.5, to (2.5,-49.5), south, underground (2.5,-47.5)->(2.5,-45.5), then the old B coal feeder (2.5,-44.5..-42.5),(2.5,-41.5),(3.5,-41.5) now sideloads ore from the west. Power: 11-pole line from the brick-line pole (69.5,-64.5) via (73.5,-70.5)...(103.5,-119.5) and pole lines y=-133.5/-125.5/-117.5 at x=108.5/114.5/120.5 plus (103.5,-125.5/-131.5).
- **Coal mine now 15 drills = 7.5 coal/s** (was 5): second line = 10 drills at x=45.5 (RIGHT) and x=49.5 (LEFT), y=-97.5..-85.5 step 3, belt x=47.5 south to y=-82.5 then west to side-load (36.5,-82.5). Poles (43.5/51.5, -96.5/-90.5/-85.5) and the link pole (47.5,-99.5). Burner pinwheel removed. Verified: coal drills mostly waiting for space (surplus), boilers hold 5 coal, coal belts full.
- **Trees and rocks:** `harvest_resource` never clears trees, but RCON `entity.destroy()` on trees/simple-entity (rocks) works and was used along every new belt route.
- **Not done / honest limits:** (1) Steel column still has single-lane plates + coal lane (7.5 plates/s, 1.5 steel/s max); its north row cannot get an outer coal belt without re-routing the B plate feed at y=-4.5. Steel is nowhere near starved. (2) Iron A at 12.7 and B at 13.5 are about 85-90% of 15 (14-feeder sideload losses; each extra 1-2 drills on rows B/A would close it). (3) A bigger power plant is needed as drills/furnaces grew (7.1).
- **Infra lessons:** (a) `commit` returned "No active Factorio server connection" and calling `reconnect()` then WIPED the world again (FLE re-init). Recovery: `restore(<hash>)`, re-apply far-reach (RCON), and then RE-PAIR EVERY UNDERGROUND BELT: restore makes all 15+ pairs two inputs. Fix script: destroy the exit over RCON, then in FLE place the exit facing the opposite way and `rotate_entity` to flow direction (the rotate "error" can be ignored); verify with an RCON loop over `underground-belt` entities that `neighbours ~= nil` (tool `ugcheck`). (b) Before moving items from a furnace/chest into the character always check `inv.insert` result (inventory is 80 slots).

## Pre-5.3 checks: power review + mall steel feed (extra task, 2026-12-03)
- **Recovery first:** the container had restarted and the world was empty. `restore(a50ea1b2)` (tag `ore-saturated`), far-reach re-applied over RCON, game.speed=4. All 40 underground belts were unpaired again; fixed with an RCON Lua script (destroy each exit, `create_entity{type="output"}`, `belt_to_ground_type` is read-only): 20 pairs, 0 unpaired. Also found iron B's east medium poles (x=11.5) were a separate electric network (26 inserters no_power); added medium pole (11.5,-44.5) linking them to the main network. Two orphan inserters at (45.5,0.5)/(45.5,3.5) have no power (left alone).
- **Step 1, power check (no changes):** 18 MW plant (10 boilers/20 engines) is not brown-out limited now: no entity is low_power; the whole factory is backed up, so real draw measured only about 0.4-0.55 MW. Electric nameplate if EVERYTHING ran at once is about 18.8 MW (111 drills 10.0 MW, 286 inserters 4.2, 82 long inserters 1.7, 30 AM1 2.25, 8 labs 0.5, pumpjacks 0.2); realistic peak is lower (inserters rarely all move), roughly 14-16 MW. Steel/stone furnaces burn coal (not electric). Verdict: OK today but little headroom; do 7.1 (36 MW) before adding the 5.3 circuit block and 6.x consumers.
- **Step 4, mall steel feed (done):** the steel bus belt x=27.5 used to end at (27.5,26.5) and was side-loading steel onto the copper belt y=27.5 (a steel plate sat on it; removed). Now (27.5,26.5) is an underground input (south) -> exit (27.5,29.5) under belts y=27.5/28.5, belt south to (27.5,32.5), east along y=32.5 to (78.5,32.5), north on x=79.5 from y=32.5 to y=-8.5 (dead end). Inserters (78.5,-8.5) and (78.5,-0.5) (west) fill the mall steel chests (77.5,-8.5) AM2 and (77.5,-0.5) medium pole, which are capped to 2 slots (`set_bar(3)`, 200 steel). Medium poles (78.5,-6.5) and (78.5,-2.5) power them. Bbox of the new route: x 27..80, y -9..33. Verified: steel reaches both chests, inserters working, 0 steel on copper belts. Materials were taken from the mall chests (96 belts, 2 undergrounds, 2 inserters, 2 medium poles).

## Pre-5.3 follow-up: research/science check + iron A/B drills (extra task, 2026-12-03)
- **Research queued:** research-speed-1, logistics-2, mining-productivity-1, battery, modules (all red+green). advanced-oil-processing still needs blue.
- **AM2 swap:** all 8 science assemblers are now Assembling Machine 2 (4 red at x=37.5, y=6.5/14.5/18.5/26.5; 4 green at y=-17.5, x=47.5..59.5), taken from the mall AM2 chest (77.5,-6.5); the 8 AM1 went into chest (86.5,-20.5). Recipes and contents kept.
- **Bug found and fixed:** labs 5 and 6 (43.5,0.5 / 43.5,3.5) got no green packs because the east feed inserters (45.5,0.5)/(45.5,3.5) had no power (the "orphan inserters" from the earlier note). Added medium pole (45.5,2.5). Now all 6 chained labs work.
- **Measured science:** the assemblers are NOT the limit (red/green assemblers sit in full_output). Theoretical AM2 capacity: 4 red = 36 SPM, 4 green = 30 SPM. Real throughput is lab-limited: 6 labs on 30 s units = 12 units/min at lab speed 1 (measured about 9 red / 12 green SPM during the window; research-speed-1 finished mid-test). **20 SPM is NOT yet reached**: it needs about 10 labs (at 30 s/unit) or shorter-unit techs / lab speed research. Not built (out of scope). Two old labs at (-13.5,20.5/24.5) are unconnected leftovers.
- **Iron A/B feeder drills:** +2 drills on row B (2.5,-75.5 DOWN) and (2.5,-71.5 UP), belt y=-73.5 extended to x=2.5; +2 drills on row D (0.5,-59.5 DOWN) and (0.5,-55.5 UP), belt y=-57.5 extended to x=0.5 (all flow west). Row B now 16 drills (feeds iron A), row D 16 (iron A west feeder). Row A was already 16 and iron B's patch-2 feeder 19, so they were not changed. Drills crafted by hand (4) with 60 copper plates from chest (84.5,-20.5).
- **Drain test (RCON, furnace products_finished with output belts cleared every ~1 game s, 299 game s): iron A 14.99/s, iron B 14.95/s** (was 12.7 / 13.5). Target 15/s reached.
- **Infra incident (2026-12-03):** the first `commit` after the drill/AM2 work failed ("No active connection"); the next call silently re-initialised FLE with an EMPTY world and the following commit (`prebuild-checks`, 20fbbc91) saved that empty world. Recovered by restoring `mall-steel-feed` (65e706f0), re-applying far-reach, re-pairing all 21 underground pairs (RCON), and REDOING step 3/2 (8 AM2, pole (45.5,2.5), research queue, 4 drills + belts). New checkpoint `prebuild-checks-v2`. **Do not use tag `prebuild-checks` (empty).** Rule: verify the world is non-empty (RCON engine count) before every commit.

## 5.3 Green Circuit Block (done 2026-12-03, 6.0 circuits/s)
Commit tag `5.3-green-circuits`. **Bbox x 15..30, y -32..-4** (north of the bus rows y=-7.5/-6.5, between iron B (x<=12) and the coal belt x=36.5), plus the circuit trunk x=29.5, y -10.5..26.5. **Measured (RCON, output belt drained, 319 game s): 5.97 circuits/s, all 10 AM2 working.** Power with everything running was about 3.6 MW, no low_power. Bus iron/copper tails stayed full, so the taps did not starve science.
- **Sizing:** 2 blocks of 3 cable AM2 : 2 circuit AM2 = 6 cable + 4 circuit AM2 = 6.0 circuits/s, needs 9 copper/s + 6 iron/s (cable 3/s per AM2; each circuit AM2 makes 1.5/s and eats 4.5 cables/s).
- **Taps (splitters, placed over RCON, no hang):** copper splitter (16.5,-8.0) facing east on the copper bus row y=-7.5, branch belt y=-8.5 east to x=22.5, then NORTH on x=22.5 (y -8.5..-30.5). Iron splitter (18.5,-6.0) on the iron row y=-6.5, branch (19.5,-5.5) S, (19.5..20.5,-4.5) E, (21.5,-4.5) N, underground (21.5,-5.5)->(21.5,-9.5) under the two bus rows and the copper branch, then NORTH on x=21.5 (y -9.5..-26.5). Both branches dead-end; the bus keeps whatever the block does not take.
- **Block layout (feed belts in the middle, one block per side):** iron x=21.5, copper x=22.5. West block assemblers at x=18.5, east block at x=25.5; cable AM2 at y=-13.5/-21.5/-29.5, circuit AM2 at y=-17.5/-25.5. West: circuit AM2 take iron with fast inserters (20.5,y), cable AM2 take copper with 2 long-handed inserters each at x=20.5 (reach over the iron belt). East: cable AM2 take copper with fast inserters (23.5,y), circuit AM2 take iron with 2 long inserters each at x=23.5. Cables move by direct insertion in the gap rows y=-15.5/-19.5/-23.5/-27.5 (2 fast inserters from each outer cable AM2, 1 each from the middle one). Outputs: fast inserters (16.5,y)/(27.5,y) onto belts x=15.5 / x=28.5 flowing south.
- **Poles:** medium at (20.5 and 23.5, -14.5/-20.5/-28.5), (23.5,-23.5), (16.5/27.5, -19.5/-27.5), linked to the iron B poles.
- **Circuit output / bus:** west belt x=15.5 -> east along y=-10.5 with underground (20.5,-10.5)->(23.5,-10.5) under the feed belts -> joins x=28.5 at (28.5,-10.5) -> (29.5,-10.5) south -> underground (29.5,-9.5)->(29.5,-7.5) under the coal belt y=-8.5 -> **circuit bus belt x=29.5 flowing south to y=26.5 (open end, buffers)**. Bus order now: iron 24.5, copper 25.5, coal 26.5, steel 27.5, (28.5 free), circuits 29.5. Belt is full and the block idles at full_output until something consumes circuits (6.3 red circuits, etc.).
- Materials: 10 AM2 (8 AM1 from chest (86.5,-20.5) + hand crafting), 21+ fast inserters from the mall, 10 hand-crafted long inserters, 13 medium poles, 2 splitters, 8 undergrounds, about 130 belts. All paired (checked).

## 6.1 Crude Oil Extraction (done 2026-12-03, 4 pumpjacks = 40 crude/s)
Commit tag `6.1-crude-oil`. **Measured: tank gained 5400 crude per 135 game s = 40/s** (4 wells x 10/s, 100% yield, infinite). Crude arrives at the Oil Zone entry; tank buffers 25000.
- **Wells/pumpjacks (all direction north, output tile = (x+1, y-2)):** field A (-286.5,-328.5) and (-280.5,-313.5) (from 4.4); field B (6-well cluster, about 385 tiles further west): (-667.5,-396.5) and (-664.5,-403.5). The generated map also has more wells: 4 more in cluster B ((-678.5,-386.5), (-677.5,-383.5), (-669.5,-407.5), (-669.5,-388.5), (-667.5,-396.5/-664.5 used)), a single one at (-387.5,381.5), and a far group at (-768,-788), (175,826), (370,-540).
- **Pipeline (underground pipe pairs 10 tiles apart, plain pipe nodes at corners/tees/pump ends):** cluster row y=-398.5 from x=-666.5 east to x=-270.5; trunk x=-270.5 south from y=-398.5 to y=-25.5; row y=-25.5 east to x=-100.5 (node). Branches: pj(-286.5,-328.5) out (-285.5,-330.5) east along y=-330.5 to tee (-270.5,-330.5); pj(-280.5,-313.5) out (-279.5,-315.5) east to tee (-270.5,-315.5); pj(-664.5,-403.5) out (-663.5,-405.5) -> (-662.5,-405.5) -> south x=-662.5 to the row at (-662.5,-398.5).
- **Storage tank at the Oil Zone entry:** (-98.5,-25.5), joined through plain pipes (-100.5,-25.5)/(-100.5,-26.5). Future refinery feed starts here (bbox of the zone is still x -140..-82, y -20..50).
- **3 pumps (REQUIRED, see lesson):** P1 (-416,-398.5) east, P2 (-270.5,-259) south, P3 (-219,-25.5) east. Each pipe segment between pumps is <= about 283 tiles.
- **Power:** medium poles: x=-284.5 (y -333.5..-397.5, 9 poles) and y=-400.5 (x -292.5..-665.5, 48 poles) linked to the field A line; P2 chain (-250.5,-277.5)...(-268.5,-261.5) from the diagonal line pole (-245.5,-281.5); P3 chain 21 poles from (-105.5,-141.5) diagonally to (-216.5,-24.5). All on the main network; 3 pumps and 4 pumpjacks WORKING.
- **LESSON (cost me hours): a connected fluid segment longer than about 300-320 pipe tiles stops accepting fluid** (pumpjack output boxes sit at 500 and mining stalls, even into an empty segment). Test: plain chain of 150 and 300 tiles flowed fine, 450 stuck. Fix: break the pipeline with a powered `pump` every <= 280 tiles (pump = engine unit + steel + pipe; engine units need an assembler, here a temporary AM1). Also: "segment id" and per-pipe amounts look equalized and misleading; a pumpjack whose box stays at 500 is the symptom.
- Capacity note: 40 crude/s feeds 2 advanced refineries (20/s each); 6.2 plans 4 -> add the remaining wells of cluster B (pumpjack + pipe to the row at y=-398.5, same pole line y=-400.5) when needed, and keep every segment <= 280 tiles.

## 6.2 Oil Refining, Plastic, Sulfur, Acid (done 2026-12-03, ADJUSTED: 2 refineries, basic oil processing)
Commit tag `6.2-oil-plant`. **Bbox x -106..-86, y -25..24** (plus water line to the lake and coal belt, below). Measured: petroleum 18/s (2 refineries x 9/s), plastic/sulfur/acid plants all produce; output chests full-capped, acid tank filling.
- **Deviations (why):** (1) `advanced-oil-processing` is NOT researched (needs blue science), so the refineries run **basic-oil-processing** (100 crude -> 45 petroleum / 5 s, no heavy/light) and **no cracking plants** are built (cracking is locked behind the same tech). Scripts can set the locked recipes but I did not use that (progression). (2) **2 refineries, not 4:** crude supply is 40/s (4 pumpjacks) = exactly 2 refineries x 20 crude/s. Add 2 more only after more wells (see 6.1 notes).
- **Crude feed:** tank (-98.5,-25.5) -> pipe south on x=-97.5 (y -23.5..3.5, underground pairs) -> crude header y=3.5 (x -101.5..-95.5), drops at x=-101.5/-95.5 into the refinery inputs (y=5.5).
- **Refineries (south-facing, basic recipe):** R1 (-100.5,8.5), R2 (-94.5,8.5), each 5x5. Petroleum outputs at (-102.5,11.5) and (-96.5,11.5) join the petroleum header y=12.5 (x -102.5..-95.5). Future advanced oil: water inputs at (cx+1,5.5) = (-99.5,5.5)/(-93.5,5.5) are kept free; heavy/light outputs at (cx,11.5),(cx+2,11.5) are free but the petroleum header y=12.5 runs right under them (cross with undergrounds).
- **Chemical plants (north-facing, centers y=17.5):** Plastic (-102.5,17.5), Sulfur (-96.5,17.5), Sulfuric acid (-90.5,17.5). Fluid inputs at y=15.5: petroleum reaches plastic (-101.5) and sulfur (-95.5) through underground pipe pairs (x,13.5)->(x,15.5) under the water header; water header y=14.5 (x -97.5..-86.5) feeds sulfur (-97.5,15.5) and acid (-91.5,15.5).
- **Items:** plastic: coal inserter (-104.5,17.5) from the coal belt end (-105.5,17.5), output fast inserter (-102.5,19.5) -> chest (-102.5,20.5) (capped 200). Sulfur: output fast inserter (-96.5,19.5) -> chest (-96.5,20.5) (capped 100) and inserter (-94.5,17.5) -> buffer chest (-93.5,17.5) -> inserter (-92.5,17.5) -> acid plant. Acid: iron plates by inserter (-88.5,17.5) from chest (-87.5,17.5) (**hand-filled, 100 iron; automate before batteries 7.4**). Acid output pipes (-91.5,19.5),(-91.5,20.5) -> storage tank (-90.5,22.5) (25000).
- **Water:** offshore pump (-58.5,61.5) (facing west, output (-59.5,61.5)) -> pipe west along y=61.5 to x=-86.5 -> north along x=-86.5 to y=14.5 -> water header. 57 plain pipes + earlier 18. NOTE: `can_place_entity` for an offshore pump returns true on dry land for scripts (my first pump at (-69.5,30.5) made no water); use `build_check_type=defines.build_check_type.manual` to find real shore spots.
- **Coal belt (automatic):** splitter (-38.5,-47.0) on the iron-A coal row y=-46.5 (flows west), branch belt y=-47.5 west to x=-105.5, then south along x=-105.5 to (-105.5,17.5) (132 belts, dead end). Verified coal reaches the plastic inserter.
- **Power:** medium poles from (-41.5,-16.5) west: (-49.5,-13.5),(-57.5,-10.5),(-65.5,-7.5),(-73.5,-4.5),(-81.5,-1.5),(-89.5,1.5),(-90.5,8.5),(-97.5,8.5) and (-90.5,13.5),(-94.5,19.5),(-99.5,19.5),(-104.5,19.5),(-87.5,19.5). No low-power machines.
- **6.2 follow-up (2026-12-03): acid iron is now automatic.** Inserter (-40.5,-15.5) taps the iron A left output belt x=-39.5 (picks (-39.5,-15.5), drops (-41.5,-15.5)) onto a belt: west along y=-15.5 to x=-83.5, corner (-84.5,-15.5), south along x=-84.5 to y=16.5, (-84.5,17.5) west, underground (-85.5,17.5)->(-87.5,17.5) under the water pipe x=-86.5. The underground exit (-87.5,17.5) replaced the iron chest; inserter (-88.5,17.5) feeds the acid plant from it. Verified: plates arrive, acid tank rising (about 33 acid/s measured in bursts, about 8/s sustained; the sulfur inserter (-92.5,17.5) is the limit). 77 belts, 2 undergrounds, 1 inserter. Costs about 0.2 iron/s from iron A. Still open (needs blue science first): advanced oil processing + cracking and the 2 extra refineries.
