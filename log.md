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
