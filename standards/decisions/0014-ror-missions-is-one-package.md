# 0014: The missions for Return of Rome are one package, with its own reader for AoE1 DE

Status: proposed
Date: 2026-12-25

## Context

The project needs to read the original missions of AoE1 DE, and to write scenarios for Return of Rome. The owner's older converter did both, together with a second tool. Its reader knew the names and texts of the original AI, which lies in the same file ([OPP-2](../opponents.md#opp-2)).

The reader could be a tool of its own in `tools/`, or a part of the project.

## Decision

- `projects/ror-missions/` is a new package with the command `ror-missions`. It has no outside dependency, and uses `tools/scenarios/`.
- The reader for AoE1 DE stands in the project, because nothing else needs it ([LAY-5](../layout.md#lay-5)). It is written new. The order of the values in the file comes from the older converter ([BOR-4](../borrowed.md#bor-4)).
- It steps over the original AI by its length and never decodes it. It reads from the player's own installation, and stores nothing.
- `tools/scenarios/` starts the scenarios for Return of Rome, in a module of its own, because every part that writes such a file needs the same marks.
- Computer players in our scenarios always carry a script of ours. Without one the tool refuses, because the game would use its own.

## Consequences

- Tests use files that they make themselves, in the same form. That the reader fits the real files is shown by running it on an installation, and no check can repeat that.
- When another project needs the reader, it moves to `tools/` ([LAY-2](../layout.md#lay-2)).
- A mission file of another version than 3.13 is refused.
