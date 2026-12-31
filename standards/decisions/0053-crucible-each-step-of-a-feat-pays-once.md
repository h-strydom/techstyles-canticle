# 0053: Each step of a feat pays once, also one added later

Status: accepted
Date: 2026-12-31

## Context

This supersedes how [0052](0052-crucible-feats.md) remembers what was paid. It kept the highest step paid of each feat, so a step put into the list below that one was never paid. Each step is to pay once.

## Decision

- What a feat counts is worked out from the save: the kept battles, the items and the Crucible runs. The save counts runs started and finished, as no battle of a run is kept.
- A step is known by its number. The save keeps for each feat the numbers it paid, and every other reached step pays.
- The result of a battle pays in the same change of the save that counts it.
- A number that a battle did not record adds nothing to a sum and meets no condition.
- Achievements are a second kind: a condition on the battles, without a pay.

## Consequences

A step put in later pays with the next result, wherever it stands. A step whose number is changed counts as new and pays too, so tuning the numbers gives a player something again. A feat that gets a new `id` pays all again. What no battle records, such as Glory spent, cannot be a feat until the save keeps it. Every result reads all battles of the save once for each number.
