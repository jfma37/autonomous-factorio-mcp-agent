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
