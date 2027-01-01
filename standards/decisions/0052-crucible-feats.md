# 0052: Feats are counted from the kept battles and paid with a result

Status: superseded by 0053
Date: 2026-12-31

## Context

The owner wants feats as standard steps, such as a first and a tenth win, that pay a small reward by themselves. A feat added later shall count what was done before, and a step must pay once, also after an import, a restart or a changed list. Counters that grow beside each result would know nothing of the past. Keeping the set of paid steps would pay again when a step's number moves.

## Decision

- What a feat counts is worked out from the save: the kept battles, the items and the Crucible runs. The save counts runs started and finished, as no battle of a run is kept.
- The save keeps for each feat the highest step it paid. Only steps above it pay.
- The result of a battle pays in the same change of the save that counts it.
- A number that a battle did not record adds nothing to a sum and meets no condition.
- Achievements are a second kind: a condition on the battles, without a pay.

## Consequences

A step put in below a paid one is never paid. A feat that gets a new `id` pays all again. What no battle records, such as Glory spent, cannot be a feat until the save keeps it. Every result reads all battles of the save once for each number.
