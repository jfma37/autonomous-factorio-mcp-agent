# Factory Layout

The as-built factory on map seed 44340, condensed from [`log.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/log.md). The log remains the authority for individual belts, inserters and poles.

**Coordinates:** x grows east, y grows south. Ore is north of the spawn (0, 0), water south. Boxes are `x_min..x_max, y_min..y_max`.

## Resources

| Resource | Nearest tile or area | Amount at survey |
|---|---|---|
| Iron | (-15.5, -50.5); box -30.5..3.5, -79.5..-49.5 | 6.71M |
| Copper | (-28.5, -61.5); box -43.5..-21.5, -83.5..-61.5 | 3.44M |
| Coal | (40.5, -82.5); box 34.5..52.5, -101.5..-82.5 | 2.79M |
| Stone | (60.5, -54.5); box 55.5..71.5, -69.5..-54.5 | 1.98M |
| Water | (-14, 34) | |
| Crude oil, field A | (-280.5, -313.5) and (-286.5, -328.5) | 300,000 per well |
| Crude oil, field B | around (-670, -395) | |
| Second iron patch | 105..123, -135..-115 | |
| Copper outpost patch | 396..425, 246..281 | |

## Main bus

It runs **south**, with consumers to the east (x over 31).

| x | Carries |
|---|---|
| 24.5 | Iron plates |
| 25.5 | Copper plates |
| 26.5 | Coal (one lane) |
| 27.5 | Steel |
| 28.5 | Gap |
| 29.5 | Electronic circuits |
| 30.5 | Advanced circuit tail (y 40..68) |

## Power

| Part | Location |
|---|---|
| Offshore pump | (-12.5, 34.5), one pump for all 20 boilers |
| First bank, 10 boilers and 20 engines | box -13..21, 16..36; boilers y=28 |
| Second bank, 10 boilers and 20 engines | box -45..-13, 16..31 |
| Boiler coal belt | y=30.5 |
| Coal mine | 21 electric drills on the coal patch |

![36 MW steam power](https://raw.githubusercontent.com/jfma37/autonomous-factorio-mcp-agent/main/docs/images/36mw-steam-power.png)

## Smelting

All furnaces are steel furnaces, except the electric ones at the copper outpost.

| Column | Furnace positions | Output |
|---|---|---|
| Iron A (24) | x=-37 and -32, box -40..-29, -42..-16 | Bus iron |
| Iron B (24) | x=2 and 7, box -1..10, -46..-13 | Steel column |
| Copper (24) | x=-19 and -14, box -22..-11, -42..-16 | Bus copper |
| Steel (24, horizontal) | rows y=-1 and 4, box -6..24, -4..7 | Bus steel |
| Stone brick (3) | box 62..76, -69..-56 | Belt to purple science |

Each iron and copper column has ore on both lanes and coal on outer belts.

![Plate smelting](https://raw.githubusercontent.com/jfma37/autonomous-factorio-mcp-agent/main/docs/images/basic-plate-smelting.png)

## Circuits

| Block | Box | Notes |
|---|---|---|
| Electronic circuits 1 | 15..30, -32..-4 | 6 cable and 4 circuit AM2; measured 5.97/s |
| Electronic circuits 2 | 14..29, -73..-54 | Copy of block 1, moved 42 tiles north, fed by the copper outpost |
| Advanced circuits 1 | 70..84, 33..69 | 6 machines and 1 cable machine; measured 0.756/s |
| Advanced circuits 2 | 99..114, 33..68 | Copy of block 1, moved 30 tiles east |
| Processing units | 31..52, 35..51 | 6 AM2 at y=42.5; acid from the tank |
| Batteries | 70..76, 40..56 | 2 chemical plants at x=73.5 |

## Oil

| Part | Location |
|---|---|
| Pumpjacks, field A | (-286.5, -328.5), (-280.5, -313.5) |
| Pumpjacks, field B | (-667.5, -396.5), (-664.5, -403.5), (-669.5, -407.5), (-669.5, -388.5), (-678.5, -386.5), (-677.5, -383.5) |
| Pipeline | y=-398.5 east, x=-270.5 south, y=-25.5 east |
| Pipeline pumps | (-416, -398.5), (-270.5, -259), (-219, -25.5) |
| Crude tank | (-98.5, -25.5) |
| Advanced refineries | (-100.5, 8.5), (-94.5, 8.5) |
| Basic refineries | (-124.5, -14.5), (-130.5, -14.5), (-136.5, -14.5) |
| Cracking block | box -101..-66, 1..45; 2 heavy and 2 light crackers |
| Plastic plants | (-102.5, 17.5), (-102.5, -6.5), (-110.5, -13.5), (-110.5, -8.5) |
| Sulfur, sulfuric acid | (-96.5, 17.5), (-90.5, 17.5) |
| Acid tank | (-90.5, 22.5) |
| Lubricant | (-72.5, 25.5) |

![Oil processing](https://raw.githubusercontent.com/jfma37/autonomous-factorio-mcp-agent/main/docs/images/oil-processing.png)

## Copper outpost

Box 393..447, 244..282: 28 electric drills and 24 electric furnaces, powered by big poles from the base, sending plates back on a trunk of about 720 belts.

## Science and mall

| Block | Box | Notes |
|---|---|---|
| Red science | 31..45, -13..29 | 4 science machines and 2 gear machines at x=37.5 |
| Green science | 34..62, -42..-14 | 4 science machines at y=-17.5 |
| Starter mall | 64..79, -22..7 | Belts, undergrounds, splitters, inserters, fast inserters, pipes, AM2, medium poles |
| Blue science | 35..55, 67..76 | 6 AM2 at y=71.5 |
| Engines | 57..71, 30..62 | 5 engine machines at x=60.5 |
| Purple science | 69..95, 74..106 | 4 AM2, rails, electric furnaces, modules |
| Yellow science | 33..64, 78..113 | Frames, LDS, electric engines |
| Labs | column x=43.5, y -11.5..24.5 | 13 labs chained along three pack belts |

Pack belts into the labs: x=40.5 carries red and blue, x=46.5 green, x=47.5 purple and yellow.

![Assemblers](https://raw.githubusercontent.com/jfma37/autonomous-factorio-mcp-agent/main/docs/images/assemblers-and-automation.png)

![Labs and science](https://raw.githubusercontent.com/jfma37/autonomous-factorio-mcp-agent/main/docs/images/labs-and-science.png)

## Rocket

| Part | Location |
|---|---|
| Rocket fuel block | box -80..-51, 4..13; 4 AM3 with their own solid fuel plants |
| Silo inputs | Belts ending at y=142.5: fuel x=32.5, processing units x=33.5, LDS x=34.5 |
| Rocket silo | (33.5, 148.5), box 29..38, 144..153 |
| Satellite block | box 38..48, 141..156 |

## Splitter settings

These are lost on older checkpoints and were kept in the log for re-applying.

| Splitter | Filter | Output priority |
|---|---|---|
| (35.5, 69.0) | engine unit | right |
| (33.5, 69.0) | none | none |
| (31, 50.5) | advanced circuit | right |
| (87, 100.5) | steel plate | left |
| (60.5, 75) | plastic bar | right |

For a splitter facing south, "left" is its **east** output.
