# 0016: A limit switches off a building or an age, and what Return of Rome adds stays on

Status: accepted
Date: 2026-12-25

## Context

The older missions got technology limits wrong again and again, because they switched off single units ([F-0031](../../research/findings/F-0031-limits-by-single-units-leave-ways-in.md)). The files of AoE1 DE switch off buildings and ages. Return of Rome also has things that AoE1 DE never had, such as gates and Trade Carts.

## Decision

The owner decided:

- A limit is applied at the same trunk as in the original. "No archery units" means that the Archery Range is off, in the form of every age.
- A single unit or technology is switched off only when the original does exactly that, or when Return of Rome has a second way in that the trunk does not cover. Each such case is listed with its reason.
- The build walks the tree of Return of Rome for each player, and fails when something forbidden can still be reached.
- What Return of Rome adds is on in every mission, as a part of the comfort of [decision 0015](0015-the-missions-are-a-faithful-reconstruction.md). It follows its trunk: no gates without walls, and no Trade Cart without the Market.

## Consequences

- The lists of single units in the older version are not taken over.
- The tree comes from the data of one build, and has to be read again after an update that changes it.
- All of this rests on how the game treats a building that is off, and that is not tried yet.
