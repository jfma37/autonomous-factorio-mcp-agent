# autonomous-factorio-mcp-agent

**Claude Code plays Factorio 2.0 from an empty map to a rocket launch**, through an MCP server built on the [Factorio Learning Environment](https://github.com/JackHopkins/factorio-learning-environment) (FLE).

The run is complete. All phases of [`TODO.md`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/TODO.md) were worked through, a satellite rocket was launched (`rockets_launched = 1`) on 2026-12-06, and the tooling built along the way is in this repository.

![Rocket silo](https://raw.githubusercontent.com/jfma37/autonomous-factorio-mcp-agent/main/docs/images/rocket-silo-buggedtexturelol.png)

## The result at a glance

| Area | Final state |
|---|---|
| Science (measured under free lab draw) | Red 36, green 30, blue 22.5, purple 25, yellow about 24 packs per minute |
| Labs | 13, with lab-speed research and 2x productivity module 1 each |
| Power | 1 offshore pump, 20 boilers, 40 steam engines (36 MW) |
| Oil | 8 pumpjacks on two fields, 3 pipeline pumps, 2 advanced and 3 basic refineries, 4 plastic plants |
| Copper | Home patch plus an outpost about 500 tiles away with a trunk of about 720 belts |
| Rocket | 1 silo with 4x productivity module 3, satellite built from real stock |
| Model | Mostly Claude Sonnet 5.5 on medium effort, sometimes high |

## Where to start

| If you want to | Read |
|---|---|
| Understand how the pieces fit together | [Architecture](Architecture.md) |
| Install and run it yourself | [Installation](Installation.md) |
| Run a session, watch it, save and load | [Operating Guide](Operating-Guide.md) |
| Look up a setting or a config file | [Server and Configuration](Server-and-Configuration.md) |
| See what Claude can call | [MCP Tools and Resources](MCP-Tools-and-Resources.md), [Python API](Python-API.md) |
| Understand saving and restoring | [Checkpoints](Checkpoints.md) |
| Understand the FLE patches | [FLE Patches](FLE-Patches.md) |
| See how the agent is instructed | [Agent Rules and Method](Agent-Rules-and-Method.md) |
| Rebuild the factory | [Ratios and Sizing](Ratios-and-Sizing.md), [Factory Layout](Factory-Layout.md) |
| Read how the run went | [Playthrough History](Playthrough-History.md) |
| Fix something that broke | [Troubleshooting](Troubleshooting.md) |
| Work on the code | [Development](Development.md) |
| Know where the documents disagree with the code | [Docs vs Code](Docs-vs-Code.md) |
| See licensing and attribution | [Credits and License](Credits-and-License.md) |

## Project goal

The author, **jfma37**, is an experienced Factorio player (Krastorio 2 and Pyanodons) who started the project as a beginner at coding and AI. The goal was to have Claude Code play vanilla Factorio 2.0 to completion and use the run as a benchmark, with a view to trying the same method on heavily modded games such as Krastorio 2, Pyanodons and SeaBlock. Space Age is deliberately left out.

## About this wiki

This wiki describes the `main` branch at commit `c81f89b` (2026-12-23). Where a document in the repository and the code disagree, the wiki follows the code and lists the difference on [Docs vs Code](Docs-vs-Code.md). It was written from the source and the project's own records; the game was not run again to write it.
