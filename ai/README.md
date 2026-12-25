# ai

The computer player: its brain, its saved situations and its list of opponents. What it has to achieve is in [goal.md](goal.md).

- **Belongs here:** code that decides what to do, and the situations it must handle.
- **Does not belong here:** code that talks to the game (it goes in `tools/`), experiments and findings (`research/`), and the files of other AIs ([OPP-1](../standards/opponents.md#opp-1)).
- **[idle](idle):** an AI without any setting. Its units still answer attacks ([F-0041](../research/findings/F-0041-a-computer-player-orders-units-of-a-test.md)).
- **[still](still):** an AI that shall leave its units alone, for tests in which a script gives all orders. [EXP-20261225-14](../research/experiments/EXP-20261225-14-stepping-back-without-other-orders/plan.md) has to show that it does.
- **May use:** `tools/`. Not `projects/` ([LAY-3](../standards/layout.md#lay-3)).
