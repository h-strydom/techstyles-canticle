# tools

Parts that more than one project can use: scenarios, maps, the game connection, match recording, the player's folder, logs and interface parts.

- **Belongs here:** a part that the leading project needs today.
- **Does not belong here:** anything that knows about one project, one mission or how the AI thinks.
- **May use:** other tools. Never `ai/`, `projects/` or `research/` ([LAY-1](../standards/layout.md#lay-1)).

Today: [interface](interface/README.md), [scenarios](scenarios/README.md), [matches](matches/README.md), [orders](orders/README.md), [techtree](techtree/README.md), [userfolder](userfolder/README.md) and [logbook](logbook/README.md).

Each tool gets its own folder, with a README that says which game it supports ([LAY-8](../standards/layout.md#lay-8)).
