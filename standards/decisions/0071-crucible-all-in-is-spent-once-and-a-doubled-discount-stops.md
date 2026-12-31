# 0071: All In is spent once, and a doubled discount stops at 80%

Status: accepted
Date: 2026-12-31

## Context

This adds to [decision 0066](0066-crucible-the-crown-shop.md), which stands. A review of the Crown Shop found two things that it leaves open. A lost battle with a life left does not move a run on, so All In could be used once more. Twice Blessed gave a fixed discount once more without a limit, and a building then took less wood than nothing.

## Decision

- All In is spent once the battle that it stands on was fought, won or lost. That battle pays double either way, as its enemy was one difficulty higher either way. A battle given up without a fallen enemy pays nothing. All In cannot leave a battle that is out. The save holds -1 for one that was fought and lost.
- A fixed discount that counts twice stops at 80% of the price of each thing, in whole numbers. A thing whose price is not known gets nothing more. What a bonus gives for nothing by itself stays free.
- The prices are in `civs/data/prices.json`, made from the technology tree by the command that makes `costs.json`.

## Consequences

The achievements read the difficulty that a battle was played on, which an All In battle keeps beside the one that pays. A new bonus with a fixed discount needs its prices made again, which a test asks for.
