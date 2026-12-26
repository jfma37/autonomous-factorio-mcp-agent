# Python API inside `execute`

## The environment

No imports are needed. `Direction`, `Prototype`, `Technology`, `Resource`, `Position`, `BuildingBox`, `EntityStatus` and all methods are already defined. Other modules can be imported as usual.

```python
pos = nearest(Resource.IronOre)
move_to(pos)
drill = place_entity(Prototype.BurnerMiningDrill, position=pos, direction=Direction.DOWN)
insert_item(Prototype.Coal, drill, quantity=5)
print(drill.position, inspect_inventory())
```

## How code runs

Python itself runs each statement, with these additions from FLE:

| Behaviour | Detail |
|---|---|
| Variables persist | Across `execute` calls, and into [checkpoints](Checkpoints.md) |
| FLE names are protected | Assigning over one (for example `nearest = 2`) raises an error |
| `return` outside a function | Ends the script |
| `print()` | Output is tagged with the line number |
| Unknown name | Raises `NameError` and stops; a misspelled call is never skipped |
| Bare `except:` | Treated as `except Exception:` so a timeout can still stop the code |
| `exit()` | Ends the script only |
| Time limit | 60 seconds per call |

## Batch helpers added by this repository

| Helper | Signature | Behaviour |
|---|---|---|
| `place_line` | `(proto, x1, y1, x2, y2, direction=None)` | One entity per tile on a straight line. The direction follows the line if omitted |
| `place_poles` | `(x1, y1, x2, y2, step=7, proto=Prototype.SmallElectricPole)` | A pole every `step` tiles, and one at the far end |
| `place_underground_pair` | `(pos_in, pos_out, direction, proto=Prototype.UndergroundBelt)` | Places the entrance and a correctly rotated exit; returns both |

`place_line` and `place_poles` raise `ValueError` for diagonal lines.

`get_entities` is also wrapped: the default radius is **30** tiles instead of FLE's 1000, and it accepts the `prototype=` keyword used in FLE's manual.

## Methods

Signatures are those of FLE 0.4.3. Defaults are shown where they matter. Read `fle://api/manual/{method}` for examples.

### Looking around

| Method | Signature |
|---|---|
| `nearest` | `(type: Prototype or Resource) -> Position` |
| `get_entity` | `(entity: Prototype, position) -> Entity` |
| `get_entities` | `(entities=set(), position=None, radius=30, prototype=None) -> list` |
| `get_resource_patch` | `(resource, position, radius=30) -> ResourcePatch or None` |
| `inspect_inventory` | `(entity=None, all_players=False) -> Inventory` |
| `can_place_entity` | `(entity, direction=UP, position=...) -> bool` |
| `nearest_buildable` | `(entity, building_box, center_position) -> BoundingBox` |
| `get_prototype_recipe` | `(prototype) -> Recipe` |
| `score` | `() -> (total, automated)` |

### Acting

| Method | Signature |
|---|---|
| `move_to` | `(position, laying=None, leading=None) -> Position` |
| `harvest_resource` | `(position, quantity=1, radius=10) -> int` |
| `craft_item` | `(entity, quantity=1) -> int` |
| `place_entity` | `(entity, direction=UP, position=..., exact=True) -> Entity` |
| `place_entity_next_to` | `(entity, reference_position, direction=RIGHT, spacing=0) -> Entity` |
| `rotate_entity` | `(entity, direction=UP) -> Entity` |
| `pickup_entity` | `(entity, position=None) -> bool` |
| `insert_item` | `(entity: Prototype, target: Entity, quantity=5) -> Entity` |
| `extract_item` | `(entity: Prototype, source: Position or Entity, quantity=5) -> int` |
| `set_entity_recipe` | `(entity, prototype) -> Entity` |
| `connect_entities` | `(source, target, ..., connection_type)` |
| `get_connection_amount` | `(source, target, connection_type=Prototype.Pipe) -> int` |
| `launch_rocket` | `(silo) -> RocketSilo` |

### Research, time and output

| Method | Signature |
|---|---|
| `set_research` | `(technology) -> list of required ingredients` |
| `get_research_progress` | `(technology=None) -> remaining ingredients` |
| `sleep` | `(seconds) -> bool`, documented for up to 15 |
| `print` | `(*args)` |
| `send_message` | `(message, recipient=None, metadata=None)`, for multi-agent setups |

FLE also ships `shift_entity`, which is not available in `execute` and is removed from the manual list.

## Quirks and workarounds

| Area | Quirk | What to do |
|---|---|---|
| Underground belts | `place_entity` always makes an **entrance** | For an exit flowing direction `D`, place it facing the opposite way, then `rotate_entity(b, D)`; or use `place_underground_pair` |
| Labs | `place_entity(Prototype.Lab)` may raise `"[processing]"` although the lab was placed | Verify through the inventory or entities |
| Empty labs | `get_entity` on one can fail or hang | Check research progress or use RCON instead |
| Splitters | Placing them through FLE hung the server during the run | Place them over RCON |
| Furnaces | `place_entity` at a drill's drop position can snap a 2x2 furnace wrongly | Use integer centre coordinates |
| Trees | `harvest_resource` on a tree tile can do nothing | Use `nearest(Resource.Wood)` and check the wood count |
| `connect_entities` | Slow and places dense poles | Use explicit loops or the helpers; small poles every 7 tiles |
| Offshore pump | `can_place_entity` returned true on dry land in the game's script check | Over RCON use `build_check_type=defines.build_check_type.manual` |
| Tech names | `electric-mining-drill` is not in the `Technology` enum | `set_research("electric-mining-drill")` |
| `sleep` | Waits assuming the speed FLE set (10) | After changing `game.speed` over RCON, a sleep covers less game time than asked. At speed 4, 15 "seconds" is about 6 game seconds |

## Call budget per `execute`

| Kind of work | Limit used in the run |
|---|---|
| Local operations (place, insert, rotate) | 25 to 35 |
| Pathfinding (`connect_entities`, `nearest_buildable`) | 3 to 4 |
| Walking | Waypoints of 35 to 40 tiles |
| `harvest_resource` | Quantity 10 at most |
| `sleep` | 15 at most |
| Printed output | Under 15 lines |
