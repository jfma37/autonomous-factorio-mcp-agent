# Factorio Log

## 0.1 Resource & Water Scan (done)
Spawn/player at (0, 0). Patches (infinite resources mod; bbox = left_top..right_bottom):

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
- Water is south (y=+34); ore is north (y -50..-100). ~85+ tiles between them, so power plant location needs thought in 0.2.
- Coal is NE, stone is E.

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

## 1.1 Self-Fueling Coal Loop (done)
- 4 Burner Mining Drills in a closed pinwheel on coal. Bounding box x 41..45, y -92..-88 (inside the coal zone 34..53, -102..-82).
- Centers and facing: (42,-91) RIGHT -> (44,-91) DOWN -> (44,-89) LEFT -> (42,-89) UP -> back to (42,-91). Each drill drops coal into the next one's fuel slot.
- Verified: after 10 s all four held 50 coal (200 total, full fuel slots) and showed WAITING_FOR_SPACE_IN_DESTINATION. That means the loop is closed and sustaining itself. Do not treat that status as a fault.
- This is a fuel buffer only; there is no output chest. Coal for other uses comes from electric drills later (2.1).
- Commit tag: `1.1-coal-loop`.
- Side effects: hand-mined 20 iron ore, 10 stone, ~10 coal. Player now stands near (43, -86). Inventory is almost empty (wood 2, coal ~2, 1 iron plate).

## 1.2 Starter Iron, Copper & Stone (done)
All burner. Commit tag `1.2-starter-mines`. Verified plates/stone are being produced.
- **Iron:** 4 drills at (-10,-60), (-8,-60), (-6,-60), (-4,-60) facing DOWN. Furnaces at (-9,-58), (-7,-58), (-5,-58), (-3,-58). Bounding box x -11..-2, y -61..-57. Furnaces hold ~70 plates each.
- **Copper:** 2 drills at (-38,-70), (-36,-70) facing DOWN. Furnaces at (-37,-68), (-35,-68). Bounding box x -39..-34, y -71..-67. Placed at x<=-34 to stay out of the iron/copper overlap. Furnaces hold ~50 copper plates each (confirmed copper-plate, not iron).
- **Stone:** 2 drills facing each other into a chest: (58,-60) RIGHT and (61,-61) LEFT, chest at (59.5,-60.5). Bounding box x 57..62, y -62..-59. Chest already held 400 stone.
- **Deviation:** The chest is an IRON chest, not wooden, because I had no wood left (it went in as furnace fuel). It holds more, so the effect is harmless.
- **No auto-refuel:** Iron furnaces ran out of fuel by the end. All 8 drills and 6 furnaces need manual coal until electric drills arrive (2.x). Refuel by pulling coal from the 1.1 pinwheel drills with `extract_item` (about 20 each; the loop refills).
- **API quirk:** `place_entity(furnace, position=drill.drop_position)` snaps to the wrong tile for 2x2 furnaces. Place furnaces at integer centers directly: (drill.x+1, drill.y+2) for DOWN-facing drills, and so on.
- Player is near (58, -57). Inventory: ~210 iron plates, 0 coal.

## 2.1 Steam Power Plant 1:10:20 (done, plant only)
Commit tag pending `2.1-steam-plant`. Bounding box x -10..18, y 16.5..36 (inside power zone, west of the bus corridor start).
- Offshore pump (-11.5, 35.5) facing UP; water pipe runs north to boiler row. Output/input: water in at pump, **electric output = steam engines at y 17..27, no poles yet** (2.2).
- 10 Boilers facing UP at y=28, x = -7.5 + 3k (k=0..9, -7.5..19.5 -> last at 16.5), chained water through each other.
- 20 Steam Engines stacked vertically above each boiler: centers (x, 24.5) and (x, 19.5), same x as the boiler.
- Boilers hold 15 coal each (hand-fed). Verified the last boiler WORKING and the last engine receiving steam.
- **Not done:** "8 Electric Drills on Coal" feeding boilers: needs poles (2.2) and a coal belt. Boilers need manual coal until then.
- Far Reach seems inactive: placement reach is ~10 tiles, so move_to before each place.
- Inventory left: pipe 50, coal ~10, stone 10, iron plate 54. Player near (16, 31). Iron furnaces at (-9..-3,-58) were refueled by borrowing coal from their drills.

## 2.2 Power Grid Backbone (done)
Small electric poles only (medium needs steel + research). All poles on one network (electrical_id 1 at plant, iron, copper, coal, stone).
- **Plant -> iron trunk:** poles at x=-8.5, y=-52.5 .. 10.5 every 7; last pole (-10.5, 17.5) touches engine (-7.5,19.5). Runs in the 6-tile gap between copper smelting (x<=-10) and steel (x>=0).
- **Copper -> iron:** auto-placed by connect_entities (dense, ~10 poles): (-33.5,-67.5) .. (-10.5,-58.5). Copper end pole at (-33.5,-67.5).
- **East trunk:** y=-52.5, x=-1.5, 5.5, 12.5, 19.5, 26.5, 33.5, 40.5, 47.5.
- **Stone branch:** (54.5,-54.5), (56.5,-58.5).
- **Coal branch:** x=40.5, y=-59.5, -66.5, -73.5, -80.5, -87.5 (at coal patch edge, next to pinwheel at x 41..45).
- Next (3.x) mining arrays need extra poles on each patch. Poles left: 4, wood 4, copper plate ~100.
- Tip: connect_entities on poles spaces them ~3 tiles apart (wasteful); place manually every 7 tiles.
- Player at about (38.5,-87.5). Plant boilers are still hand-fed coal (~15 each).

## 2.3 Starter Research Lab (done)
Commit tag `2.3-labs`. Researched Automation, Logistics, Steel Processing. Electronics was already researched.
- 2 Labs at (-13.5, 20.5) and (-13.5, 24.5), west of the steam plant. Powered by a new pole at (-11.5, 22.5) (wired to (-10.5, 17.5)). Temporary home, outside the science zone: labs are 3x3 and can be picked up and moved later.
- Used 80 hand-crafted red packs (all consumed).
- **FLE bug:** `place_entity(Prototype.Lab)` raises "[processing]" yet the lab IS placed (check inventory). `get_entity`/`get_entities` on empty labs fail or return 0 because Lua sends lab_input as `[]`. Workaround: build the entity by hand and insert (the call errors with "'list' object has no attribute 'items'" but packs do go in):
  `from fle.env.entities import Lab, Dimensions, TileDimensions` then `Lab(name='lab', position=..., direction=Direction.UP, energy=0, type='lab', dimensions=Dimensions(width=3,height=3), tile_dimensions=TileDimensions(tile_width=3,tile_height=3), prototype=Prototype.Lab, health=1, warnings=[], status=EntityStatus.NORMAL)`.
  `set_research` / `get_research_progress` work fine.
- Furnace fuel: iron furnaces at (-9..-3,-58) are out of coal again. Leftover: iron 14, copper 39, poles 3, pipe 41.

## 3.1 Prep: resource grind (done; 3.1 build itself NOT started)
Commit-tagged via auto-saves. Player near (-22,-62). Inventory: 23 electric drills, 24 stone furnaces, 48 inserters, 200 belts, 51 small poles, 1290 coal, 74 iron, 420 copper.
- **Unlock quirk:** electric-mining-drill needs its own tech: `set_research("electric-mining-drill")` (string; not in Technology enum), 25 red packs. DONE. Labs at (-13.5,20.5/24.5).
- **Boilers are hand-fed** (10 boilers y=28, x=-7.5+3k). They ran dry once; refilled 5 coal each. Plant needs a coal feed (2.1 leftover).
- **Coal mine:** 2 electric drills (37.5,-96.5) RIGHT & (41.5,-96.5) LEFT -> iron chest (39.5,-96.5); pole (39.5,-94.5). Chest fills fast (1600 coal).
- **Temp iron compounding row:** 7 electric drills y=-66.5, x=-0.5,-3.5,...,-18.5 (DOWN) each dropping into a stone furnace at (x+0.5,-64); poles at (-1.5/-7.5/-13.5/-19.5, -64.5). Furnaces fueled 20 coal. REMOVE the furnaces/poles at y=-64.5 when the belt goes in.
- **Temp copper row:** 5 electric drills y=-76.5, x=-44.5..-32.5, furnaces at (x+0.5,-74), poles (-33.5/-36.5/-42.5,-74.5). Used for copper for 3.2.
- Sleep() fast-forwards game time a lot (15 s sleep ~ hundreds of plates).
- **Stone furnace = 0.3125 plates/s**, so 24 of them = 7.5/s, not 15/s. 15/s needs steel furnaces (5.2).

### 3.1 planned layout (not yet built)
- Belt A y=-64.5, drills north (y=-66.5, DOWN) + south (y=-62.5, UP), x=-18.5..2.5 step 3 (8 per row). Belt B y=-74.5, drills y=-76.5 DOWN and y=-72.5 UP, same x. Poles at y=-68.5/-60.5 and -78.5/-70.5 every 6 tiles. Both belts flow WEST to x=-22.5, merge, south to y=-44, then to the furnace column.
- Column x -40..-29, y -42..-18: out belt|ins|furnace|ins|ORE belt|ins|furnace|ins|out belt, 12 furnaces per side. Hand-fuel furnaces with coal.

## 3.2 Copper Mining & Smelting (done, with deviations)
Bounding boxes: mining x -46..-28, y -85..-60; belt to column x -33..-15, y -49..-48; smelting column x -21..-10, y -42..-8. Verified: all 24 furnaces WORKING, only copper plates on the output belt, output inserters now WAITING_FOR_SPACE (belt backed up, nothing consumes yet).
- **Drills: 26, not 30.** 4 columns x 7 slots: belt1 x=-40.5 (W drills x=-42.5 RIGHT, E x=-38.5 LEFT), belt2 x=-32.5 (W x=-34.5 RIGHT, E x=-30.5 LEFT), y=-81.5..-63.5 step 3. Two spots, (-42.5,-75.5) and (-42.5,-63.5), refuse placement (unknown blocker). 26 drills = 13 ore/s, far above the 7.5/s that 24 stone furnaces can smelt. I left 2 drills in inventory.
- **Mixed ore risk:** iron starts about x=-28.5 near y>-62. East drills (x=-30.5) at y=-63.5/-66.5 might touch it; so far only copper-plate seen.
- **Belt path (one serpentine belt, both lanes):** (-40.5,-62.5) north to (-40.5,-84.5), east to (-32.5,-84.5), south along x=-32.5 to (-32.5,-48.5), east along y=-48.5 to (-15.5,-48.5), south on x=-15.5 as the column ore belt to y=-16.5. 3.1's iron belt must cross it at about (-22.5,-48.5): use underground belts.
- **Column (12 furnaces per side, 2x2 stone furnaces):** west furnaces x=-18, east x=-13, y=-39..-17 step 2. Input inserters x=-16.5 (west) and x=-14.5 (east); output inserters x=-19.5 and x=-11.5. Output belts x=-20.5 (west) and x=-10.5 (east), flowing south. West belt turns east along y=-13.5 and side-loads into x=-10.5. **OUTPUT: copper plates at (-10.5,-8.5), belt end.**
- Power: poles at x=-19.5/-16.5/-11.5, y=-38.5+4j (j=0..5). Mining poles at x=-44.5/-36.5/-28.5, y=-80.5..-62.5, plus links (-40.5,-60.5), (-31.5,-60.5). Connected to the grid via (-28.5,-61.5).
- Furnaces were hand-fueled with 20 coal each; this runs out (about 0.0225 coal/s each). Refuel with `insert_item` until a coal lane exists (3.3).
- Old temp copper row and burner copper drills (3.1 prep) were removed. Copper plates left: ~920 in inventory.
- Boilers are still hand-fed (refilled with 25 coal each this session). Plant needs a coal feed.
- Bug found: `connect_entities` from a belt end to its own start tile is a no-op. Place corner tiles by hand and rotate with `rotate_entity`. Also place the last tile of every manual run.

## 3.1 Iron Mining & Smelting (done, with deviations)
Bounding boxes: mining x -21..4, y -80..-61; belt x -35..-22, y -75..-44; smelting column x -40..-29, y -42..-8. Verified: all 24 furnaces WORKING, only iron plates on the output belt (136 on belt, furnaces hold 26-39 each), output backed up because nothing consumes it yet.
- **Drills: 30** in four rows. Belt A y=-64.5: north row y=-66.5 DOWN x=-18.5..2.5 (8), south row y=-62.5 UP x=-18.5..2.5 (8). Belt B y=-74.5: south row y=-72.5 UP and north row y=-76.5 DOWN, x=-18.5..-0.5 (7 each). Belts flow WEST to x=-22.5, then south. Belt A side-loads onto the x=-22.5 belt at y=-64.5.
- **Belt path:** x=-22.5 south to y=-50.5, underground (-22.5,-49.5)->(-22.5,-47.5) under the copper belt at y=-48.5, south to y=-44.5, west along y=-44.5 to x=-34.5, then south on x=-34.5 as the column ore belt to y=-16.5.
- **Column:** furnaces x=-37 (W) and x=-32 (E), y=-39..-17 step 2. Input inserters x=-35.5/-33.5, output inserters x=-38.5/-30.5. Out belts x=-39.5 (turns east along y=-13.5 and side-loads) and x=-29.5. **OUTPUT: iron plates at (-29.5,-8.5), belt end.**
- Poles: column x=-38.5/-35.5/-30.5, y=-38.5+4j; link (-25.5,-38.5) to the copper column. Mining: y=-79.5/-69.5/-60.5 at x=-17.5/-11.5/-5.5/0.5, links (-20.5,-66.5/-71.5/-77.5).
- 24 stone furnaces = 7.5 plates/s. Furnaces hand-fueled with 20 coal each. The 30 drills mine 15 ore/s; the rest backs up. 5.2 steel furnaces doubles output.
- Removed: temp iron furnaces/poles at y=-64, all burner iron drills and furnaces.
### Important fixes found this session
- **Power plant only half works:** only the engine at (-7.5,19.5) touched a pole, so the whole factory ran on 0.9 MW and drills showed NO_POWER. Added poles at y=16.5, x=-6.5,-0.5,5.5,11.5,17.5, covering the 10 TOP-row engines (9 MW). The 10 bottom-row engines at y=24.5 have no pole coverage (engines are adjacent, no gap); they would need rebuilding with a pole gap. Boiler k=0 was also out of fuel (refilled 20).
- **Underground belt placement:** `place_entity(UndergroundBelt, direction=D)` makes an INPUT. For the exit, place it with the OPPOSITE direction (UP for a DOWN flow), then `rotate_entity(b, Direction.DOWN)`: result is output, direction DOWN, paired (`connected_to` set). `connect_entities` with UndergroundBelt did not place any.

## Automated coal supply (done; extra task, not in TODO)
Verified by emptying fuel: 4 furnaces (2 per column) refilled to 5 coal from the belt, and boiler (-1.5,28) refilled to 5. All 11 coal drills WORKING/backed-up (belts full).
- **Coal mine (x 36..53, y -101..-82):** 11 electric drills. Furnace line F: 3 drills x=38.5 (y=-99.5,-96.5,-93.5, LEFT) onto belt x=36.5. Power line P: 8 drills, W x=46.5 (y=-93.5,-87.5,-84.5, RIGHT), E x=50.5 (y=-99.5,-93.5,-90.5,-87.5,-84.5, LEFT) onto belt x=48.5. Four spots (46.5,-99.5/-96.5/-90.5) and (50.5,-96.5) were blocked by trees that `harvest_resource` would not remove; moved to y=-87.5/-84.5. Old chest-drills, burner pinwheel, chest removed.
- **Poles:** (40.5,-94.5),(40.5,-100.5); (44.5,-91.5),(44.5,-85.5),(47.5,-82.5),(52.5,-85.5),(52.5,-91.5),(52.5,-98.5).
- **Furnace coal belt F:** x=36.5 south (y -99.5..-49.5), west along y=-48.5 to (-14.5,-48.5), where it side-loads onto the copper column ore belt (east lane). Copper ore side-loads from the west (other lane) because a dummy belt (-15.5,-49.5) now feeds the head from behind. 
- **Iron branch F2:** two inserters at (-11.5/-12.5,-47.5) tap coal off F (pole (-10.5,-47.5)) onto a belt along y=-46.5, west: underground (-14.5)->(-16.5) under the copper ore belt, underground (-21.5)->(-23.5) under the iron belt x=-22.5, then to (-36.5,-46.5), down, and east along y=-44.5 into the iron column head (-34.5,-44.5), where ore (from east) and coal (from west) side-load onto separate lanes. Dummy belt (-34.5,-45.5).
- **Consequence:** each column's ore lane is now single-lane (max 7.5 ore/s), exactly what 24 stone furnaces use. Furnaces fuel themselves from the coal lane.
- **Power belt P:** x=48.5 south (y -99.5..29.5), west along y=30.5 to x=-8.5, under the boiler row. 10 inserters at (x,29.5), x=-7.5+3k, dropping up into each boiler. Poles (-12.5,29.5) and (-5.5/0.5/6.5/12.5/18.5, 29.5).
- Stashed surplus: chest (30.5,-86.5) has ~1200 coal + 800 copper plates; chest (32.5,-86.5) has 1100 iron plates.
- Tip: `harvest_resource` on a tree position can silently do nothing; use `nearest(Resource.Wood)` and check the wood count.
- Not yet done: boiler capacity is still the top-row-only 9 MW (see 3.1 note); the 8-drill power line gives 4 coal/s, enough for full 18 MW if bottom engines are ever wired.

## 3.3 Main Bus Trunk (done, relocated and simplified)
**Bus moved:** the plan's corridor (x -8..14, y 0..130) is blocked by the steam plant (x -10..21, y 16..36) and its coal belt at y=30.5. **New Main Bus corridor: x 24..30, y -9..130, running SOUTH. Claimed zone: x 24..30; consumers go EAST of x=31.** Overrides the 0.2 bus/consumer zones (mall, circuits, science at x 20..100 must start at x>=32).
- **Belts (west to east), each ends open at (x, 26.5):** x=24.5 IRON (both lanes), x=25.5 COPPER, x=26.5 COAL (one lane, inserter-fed), x=27.5 RESERVED (4th belt), x=28.5/29.5 = 2-tile gap.
- **Deviation:** TODO said iron 2 lanes + copper 1 lane + coal 1 lane. I used a full belt each for iron, copper and coal (no lane sharing), because merging copper and coal onto one belt needs a belt crossing. Iron is the only belt with both lanes in use.
- **Iron:** output (-29.5,-8.5) -> (-29.5,-7.5) -> east along y=-6.5 to x=23.5 -> south on x=24.5.
- **Copper:** output (-10.5,-8.5) -> (-10.5,-7.5) -> east along y=-7.5 to x=24.5 -> south on x=25.5.
- **Coal:** 2 inserters at (47.5,-8.5) and (47.5,-7.5) tap the power belt P (x=48.5), dropping onto (46.5,-8.5)/(46.5,-7.5); west along y=-8.5 to x=27.5, south on x=26.5. Poles: x=45.5, y=-47.5,-40.5,-33.5,-26.5,-19.5,-12.5,-9.5, tied to the east trunk at (47.5,-52.5). The tap is about 1.6 coal/s max.
- **Verified:** at y=22 each belt carried only its own item (iron 48 plates on 6 belts, copper 48, coal 24 = one lane).
- **Next steps:** the bus stops at y=26.5. Power belt P crosses the corridor at y=30.5, so extend with underground belts (enter y=29.5, exit y=31.5) for each bus belt. Iron is a stone-furnace 7.5/s until 5.2.

## 4.1 Automated Red Science (done)
Commit tag `4.1-red-science`. Bounding box x 30..48, y 5..29 (east of bus, north of power belt P y=30.5, west of P belt x=48.5). Verified: reds ran, labs consumed packs (stone-wall and military finished). Did not measure SPM.
- **Deviation:** Assembling Machine 1 (not AM2): 3 reds = ~18 SPM, not 20. Upgrade to AM2 when 4.3 mall makes them.
- **Bus extension:** coal bus end tile (26.5,26.5) removed (it would have fed the copper row). Iron: (24.5,27.5) -> y=28.5 east -> (33.5,28.5) north -> side-loads onto M at (33.5,26.5) from the south. Copper: (25.5,27.5) east y=27.5 -> (31.5,27.5) north -> (31.5,25.5) east -> (33.5,25.5) south, side-loads M from the north. Dummy belt (32.5,26.5).
- **Mixed belt M** (iron one lane, copper other): (33.5,26.5) east, (34.5,26.5) north up x=34.5 to y=6.5, east along y=6.5 to x=47.5, south along x=47.5 to y=21.5, west along y=21.5 to x=41.5 (end).
- **Assemblers (AM1):** Gear G (37.5,18.5); Red R1 (37.5,22.5), R2 (37.5,14.5), R3 (41.5,18.5). Belt-feed inserters at x=35.5 (y=14.5/18.5/22.5) and (41.5,20.5). Gear inserters (37.5,20.5) down, (37.5,16.5) up, (39.5,18.5) right.
- **Labs (6), each red feeds a lab pair:** R1 -> (37.5,24.5) -> L (37.5,26.5) -> (39.5,26.5) -> L (41.5,26.5). R2 -> (37.5,12.5) -> L (37.5,10.5) -> (39.5,10.5) -> L (41.5,10.5). R3 -> (43.5,18.5) -> L (45.5,18.5) -> (45.5,16.5) -> L (45.5,14.5).
- **Poles:** x=35.5 y=12.5/16.5/20.5/24.5; (39.5,12.5/20.5/24.5); (43.5,16.5/20.5); link (30.5,16.5), (23.5,16.5) to plant pole (17.5,16.5).
- **Labs are different:** the old labs at (-13.5,20.5/24.5) were moved here. Lab-touching `get_entity` calls were very slow (about 2 min, MCP backgrounds them, then `reconnect()` and they finish). Inventory had to be checked by research completing.
- Green science (4.2) can extend M-adjacent: iron+copper are on M. Spare space x 30..48, y -5..4.
- Inventory left: ~470 iron plate, 0 labs, 0 inserters, 2 small poles, ~12 belts.
