# 0012: All of Canticle is under the GPL-3.0

Status: accepted
Date: 2026-12-25

## Context

Canticle began under the MIT licence, because the owner's older tools had it. MIT lets anyone put the code in a closed program. The GPL also lets anyone use and change it, but a version that is shared must stay open.

[Decision 0011](0011-the-scenario-parser-is-gpl.md) kept one folder under the GPL, because of a library. That needed rules on who may import what, and Crucible and the missions would soon have needed the library too.

## Decision

The owner chose the GPL-3.0 for the whole repository: it starts open and stays open. This replaces decision 0011, and what [decision 0007](0007-game-art-is-in-the-repository.md) says about MIT.

- Every part may import `tools/scenarios/` and AoE2ScenarioParser, within the [layout rules](../layout.md).
- The licence covers our own work. `borrowed/` keeps its own terms, and the art of the games stays under Microsoft's rules ([BOR-5](../borrowed.md#bor-5)).
- Code from others must have a licence that fits the GPL-3.0. MIT, BSD and Apache-2.0 do.

This is our reading of the licences, and not legal advice.

## Consequences

- No limits inside the repository because of a licence.
- What was published before this record can still be used under MIT by those who have it.
- AoE2Control is a closed program. Before we share code that runs inside it, a new record says how that fits with the GPL. For code that is only ours, we can add an exception.
- Going back to MIT would need the consent of everyone who contributed, and code without the library.
- The licence of the text on a later public site is decided with that site.
