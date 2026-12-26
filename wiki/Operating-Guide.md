# Operating Guide

## Daily start

1. Start Docker Desktop and wait until the engine is running.
2. In the project folder, start the server. Do not use `down -v`.
   ```shell
   docker compose up -d --wait
   ```
3. Start Claude Code, or resume the previous conversation:
   ```shell
   claude --model sonnet --effort medium
   claude --continue --model sonnet --effort medium
   ```
4. Once `factorio-fle` is green under `/mcp`, paste the startup prompt:
   ```text
   Call reconnect(), check view_history() / list_tags() to restore our latest checkpoint if the server reset on startup, verify fle://status, log.md, and TODO.md, and tell me which step in TODO.md is next.
   ```

## Giving tasks

The method that worked is **one small task per prompt**, taken from `TODO.md` by number:

```text
Execute 5.1 Steel Smelting Line from TODO.md and stop.
```

Asking for whole chains of work in one prompt stalled after a few minutes. See [Agent Rules and Method](Agent-Rules-and-Method.md).

<details>
<summary>All prompts used in the run, by phase</summary>

| Phase | Prompts |
|---|---|
| 0 Survey | Initialize per CLAUDE.md, then 0.1 Resource & Water Scan; 0.2 Factory Zone Reservation |
| 1 Burner loop | 1.1 Self-Fueling Coal Loop; 1.2 Starter Iron, Copper & Stone |
| 2 Steam and research | 2.1 Steam Power Plant; 2.2 Power Grid Backbone; 2.3 Starter Research Lab |
| 3 Smelting | 3.1 Iron; 3.2 Copper; 3.3 Main Bus Trunk |
| 4 Red and green | 4.1 Red Science; 4.2 Green Science; 4.3 Capped Starter Mall; 4.4 Core Mid-Game Research |
| 5 Steel and circuits | 5.1 Steel Line; 5.2 Steel Furnace Upgrade; 5.3 Green Circuit Block |
| 6 Oil and blue | 6.1 Crude Oil; 6.2 Oil and Sulfur Plant; 6.3 Red Circuits; 6.4 Blue Science; 6.5 Late-Game Research |
| 7 Purple and yellow | 7.1 36 MW Power; 7.2 Stone Brick; 7.3 Purple Science; 7.4 Blue Circuits & Batteries; 7.5 Yellow Science; 7.6 Lab Productivity |
| 8 Rocket | 8.1 Rocket Fuel; 8.2 Silo & Modules; 8.3 Satellite; 8.4 Launch |

</details>

## Watching the agent

1. Start the Factorio 2.0.73 client (from factorio.com) with the same mods.
2. **Multiplayer → Connect to address →** `127.0.0.1:34197`.
3. To lock the camera on the agent's character, open the chat and paste this line (press it twice if Factorio warns about achievements):

```lua
/c local me = game.player; script.on_event(defines.events.on_tick, function() if not me.valid then return end; for _, c in pairs(me.surface.find_entities_filtered{type="character"}) do if c ~= me.character then me.set_controller{type=defines.controllers.cutscene, waypoints={{position=c.position, transition_time=0, time_to_wait=1}}}; break end end end)
```

## Saving and loading

| Action | Tool |
|---|---|
| Save | `commit(tag_name, message)` |
| Load | `restore(ref)`, a tag name or a commit ID |
| List | `view_history(limit)`, `list_tags()` |
| See what ran | `view_code()` or `view_code(tag)` |

Commit at each completed milestone: everything since the last checkpoint is lost when the server or `/mcp` restarts. Check that the reported entity count is not 1 (an empty world holds only the character). Details are in [Checkpoints](Checkpoints.md).

## After every restore

`restore` rebuilds buildings but not everything about the session. Work through this list before building:

1. Re-apply the reach bonuses and the game speed over RCON (commands below). The restore resets the force, which drops the bonuses, and FLE sets the speed back to 10.
2. Fix whatever the restore report lists as incomplete.
3. Queue research again. The queue is not part of a checkpoint, and idle labs make every science belt back up.
4. Re-check machines you had toggled, such as cracking plants.
5. Define again any variable the report names as undefined.
6. Only when the report calls it an **older** checkpoint: re-pair all underground belts (checking that the input end is upstream) and re-apply splitter filters and priorities, inserter filters, modules and chest limits.

## RCON

RCON listens on `127.0.0.1:27000` (or `RCON_PORT` from `.env`). The password is in `config/rconpw`. Scripts should read it from there and never print it or write it into `log.md` or a note, because those files are pushed to GitHub.

Reach bonuses:

```lua
/c local f=game.forces.player f.character_build_distance_bonus=5000 f.character_reach_distance_bonus=5000 f.character_resource_reach_distance_bonus=5000
```

Game speed (the run used 4):

```lua
/c game.speed=4
```

Notes from the run:

- An RCON command cannot contain line breaks. Use `string.char(10)` if a string needs one.
- A Lua command with an error tends to return an empty string.
- In Git Bash, set `MSYS_NO_PATHCONV=1`, or a leading `/c` is rewritten into a path.
- Do not run two RCON commands in parallel.
- `/c` and `/sc` commands disable achievements on the save.

## Optional auto-push of progress notes

[`.claude/hooks/auto_push.py`](https://github.com/jfma37/autonomous-factorio-mcp-agent/blob/main/.claude/hooks/auto_push.py) is a Claude Code **Stop hook** that commits and pushes the progress files after each turn, without using model tokens. It is **off by default**. To enable it, copy `.claude/settings.local.json.example` to `.claude/settings.local.json`, or merge its `hooks` block into yours.

| Behaviour | Detail |
|---|---|
| Branch | Only runs while `main` is checked out |
| Files committed | `log.md`, `TODO.md`, `notes/`, `bugs/`, `references/`, `CLAUDE.md` |
| Commit message | `Auto-save progress (date time)` |
| Push | Pushes `main` as it is, **including your own unpushed commits** |
| Prompts | Disabled, with a 30-second limit per Git command |
| On failure | Shows a message and logs to `.claude/hooks/auto_push.log`. It does not rebase |
