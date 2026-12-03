# Project Overview
Hello! I'm jfma37, a Factorio enthusiast (completed Krastorio 2 and Pyanodons a couple times now and waiting for SeaBlock 2.1), and I began this project as a total noob at coding and AI. What I have in mind for this project is to make Claude Code play Factorio until it completes it, no Space Age DLC unfortunately, as it would break lots of things imo, and then use the data collected as a benchmark to possibly try the same method for modded runs!

The main repo framework is not mine, as I cloned it, although I did make some substantial modifications in how it runs and works, all by trial-and-error while actually learning how to code! Surprisingly, it wasn't as difficult as I'd imagined, but I'm sure an epxperienced coder/developer would be able to optimize everything even more than I already will.

I hope this project will be able to provide with a fun insight on how AI works with lots of data at hand, managing multiple tasks and respecting a given order of events to bring to completion.

# Claude Code Plays Factorio
This repository makes it easy for you to build your own Claude Code agents to play Factorio.

```shell
# Clone this repo
git clone https://github.com/JackHopkins/claude-code-plays-factorio.git
cd claude-code-plays-factorio

# Install FLE
uv add factorio-learning-environment

# Start open world
fle cluster start -s open_world

# Run Claude Code
claude
```


## Overview
This project connects Claude AI to Factorio via the [Factorio Learning Environment](https://github.com/JackHopkins/factorio-learning-environment), allowing Claude to write and execute Python code to build factories, automate production lines, and solve complex engineering challenges in the game. Claude interacts with the game world through a resource-based API, making decisions and building increasingly sophisticated automated systems.

## How It Works
Claude operates as an expert automation engineer within Factorio's world of Nauvis. The system provides:

- **Code Execution:** Claude writes Python scripts to perform game actions
- **Resource Observation:** Real-time access to game state through REST-like resources
- **Version Control:** Git-like commit/restore system for rapid iteration and experimentation
- **Visualization:** Factory state rendering for debugging and monitoring
- **Persistent Memory:** Local workspace for maintaining knowledge between sessions

## Key Components

- Resources (fle://): Read-only access to game state (inventory, entities, position, etc.)
- Tools: State-modifying actions (execute code, render views, version control)
- Workspace: Local filesystem for documentation, notes, and learning patterns

## API Overview

### Resources (Observation)
fle://status - Connection status
fle://entities/{x}/{y}/{radius} - Entity information in area
fle://inventory - Current inventory
fle://position - Player position
fle://recipe/{name} - Recipe details
fle://metrics - Production statistics
fle://render/{x}/{y} - Visual factory state

### Tools (Actions)
execute(code) - Run Python code
commit(tag, message) - Save game state
restore(ref) - Revert to previous state
render(x, y) - Generate visualization


Claude can:
Build Mining Operations: Automated ore extraction with self-fueling systems
Create Production Lines: Multi-stage processing from raw materials to finished goods
Manage Power Infrastructure: Steam engine setups with boilers and offshore pumps
Design Belt Systems: Complex logistics networks for material transport
Research Technology: Automated lab setups for unlocking new capabilities
Optimize Throughput: Calculate and implement efficient production ratios
