# Checkpoints

Factorio's own saving cannot be used here: FLE keeps Lua functions in the game's `storage`, so `game.server_save`, `/server-save` and autosave crash the server with `Cannot serialise lua functions`. **`commit` is the only safe way to save.**

## Commit

`commit(tag_name, message=None)`:

1. Refuses to run without a working RCON connection.
2. Reads every building on the map and items lying on the ground, however far from the spawn, in compressed batches of 2000.
3. Adds settings that FLE leaves out (see below), plus inventories, research state and your script's variables.
4. Stores this as a Git commit and tag, together with the code run since the previous checkpoint.
5. Reports the short commit ID, the number of entities and any variable it could not save.

It takes about 3 seconds for 9,000 entities and about 15 for 35,000, at any game speed.

## Restore

`restore(ref)` accepts a tag, the original name given to `commit`, or a commit ID. It:

1. Resets the force and removes its buildings.
2. Generates the land under far-away buildings, which a restarted server has not created yet.
3. Builds everything again, then applies the settings.
4. Puts back inventories, research and variables.
5. Reports how many buildings came back and lists those that did not, and which variables are now undefined.

## What is and is not saved

| Saved | Not saved |
|---|---|
| Buildings anywhere on the map, and items on the ground | Trains and station names |
| Which end of an underground belt is the exit | Circuit wires and their settings |
| Splitter filters and input/output priorities | Logistic requests |
| Inserter filters, filter mode and stack size override | Items inside underground belts and splitters |
| Modules and other inventory contents, chest limits | The research queue |
| Fluids | Force bonuses such as the reach bonuses |
| Rocket parts in the silo, assembler mirroring | The game speed (FLE sets 10 after a restore) |
| Inventories and research state | |
| Variables, functions and imports from `execute` | |

A variable that cannot be packed (generators and locally defined classes such as namedtuples, for example) is named by `commit`, and is undefined after `restore`.

After a restore, follow the [checklist](Operating-Guide.md#after-every-restore).

## Names

Spaces and characters that Git or Windows do not allow (such as `: ? * < > | "`) become dashes: `Phase 3: 4.1 done?` is stored as `Phase-3-4.1-done`, and `restore` finds it under either name. A name that cannot be turned into a valid Git tag is rejected. On Windows a few reserved names such as `nul` cannot be a tag; the commit is still saved and the message gives its ID.

## Where checkpoints live

| Path | Content |
|---|---|
| `.claude-code/instance_<RCON port>/` | A Git repository (handled by `dulwich`) with one commit per checkpoint |
| `.claude-code/instance_<RCON port>.py` | Code run since the last checkpoint; survives an MCP restart |
| `.claude-code/connected.lock` | Lock that lets only one MCP server per project connect |

The folder is in `.gitignore`. **Checkpoints are local and are not part of this repository**, so a fresh clone has none, including the ones named in the project's records.

## Older checkpoints

Checkpoints made before the rewrite (including the tag `rocket-launched`, commit `5fe0938d`) only cover 500 tiles around the spawn and lack underground exits, filters, splitter priorities, modules and chest limits. `restore` warns when it loads one.

During the run, tag names in `view_history` could point one commit too early. The patched `commit` fixes this for new checkpoints; for old ones, restore by commit ID.
