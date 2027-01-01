# 0072: The end of discounts is on the whole price

Status: accepted
Date: 2026-12-31

## Context

This changes a part of [decision 0071](0071-crucible-all-in-is-spent-once-and-a-doubled-discount-stops.md). There a doubled fixed discount stopped at 80% by itself. Beside it stand what the game gives a civilization, factors, Boons, items and achievements, and together they took up to 86%. The owner's rule is that the cap is on all of them summed.

## Decision

- No price goes below 20% of what the game asks, and 10% for a computer player. Everything counts, what the game gives by itself included.
- The script alone is cut, in `give/floor.py`, which is the one place that knows a whole price. What the game gives is counted as it stands in the Imperial Age.
- What one thing makes free stays free, and so do the buildings that `data/caps.json` names.
- The prices are in `civs/data/bases.json`, made by the command that makes `costs.json`.

## Consequences

A card can name a larger discount than the script gives. In an early age a price can stay above the end, where the game's own discount grows later.
