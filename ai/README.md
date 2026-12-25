# ai

The computer player: its brain, its saved situations and its list of opponents. What it has to achieve is in [goal.md](goal.md).

- **Belongs here:** code that decides what to do, and the situations it must handle.
- **Does not belong here:** code that talks to the game (it goes in `tools/`), experiments and findings (`research/`), and the files of other AIs ([OPP-1](../standards/opponents.md#opp-1)).
- **[idle](idle):** an AI that does nothing, for tests in which a script gives all orders.
- **May use:** `tools/`. Not `projects/` ([LAY-3](../standards/layout.md#lay-3)).
