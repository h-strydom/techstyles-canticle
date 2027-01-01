# 0058: Wild boons take something for what they give, and may spoil each other

Status: proposed
Date: 2026-12-31

## Context

The boons of [decision 0051](0051-crucible-a-run-has-one-theme.md) are small and only give. The owner asked for some that turn a run on its head, each with a price, and decided that picking two that work against each other is the player's mistake to make.

## Decision

- A wild boon says what it gives and what it takes, in two lines. A pick holds at most one. The Grand Melee has none.
- Twenty ideas are wild boons, one of them as six (a specialist for each group). The data is in `melee/data/pool.json`. Greedy and Trade-In change the run only, so no match can show them: they are in `run/data/boons.json`.
- No boon is left out because of what is in hand, except where with it no soldiers could be trained at all. Which boon spoils which is kept as `spoils`, for an achievement. No offer reads it.
- A specialist is offered only to a civilization that can train the unit, People's Guard only where the unique unit costs gold, Greedy neither at the highest difficulty nor in the last pick of a run, where nothing follows, and Trade-In not with an empty hand.
- What is given follows from the boons held, never from the order of the picks: factors first, then what is added, then what is set. What is kept off or moved between costs is done again each second.
- Where all of a price is in gold (Mercenaries), People's Guard moves nothing out of it.
- One match of its own shows them. It reads a few units of each effect, not all of them, as they are too many to read.

Choices made where the idea could not be given as said:

| Boon | What is given |
|---|---|
| Pilgrim's Road | The two Relics lie beside your Town Center. No command puts one into a Monastery |
| Merchant Prince | Trade Carts and Cogs work three times as fast, as the game itself raises trade gold. The Market fee is set to 0 again every second, so that no later research brings one back |
| Living Fortress, Boots Only | The attack factor is on the one kind of attack that these have |
| Head Start | The price is what the two ages cost, 1,300 food, 200 gold and 290 seconds. Our technology data holds no prices, so the numbers are written by hand |
| Old Guard, Stranger's Oath, People's Guard | They name your unit slot: the unit there is written in when the battle is made. Stranger's Oath never draws the one that stands there |

## Consequences

A wild boon is offered only once the match proved it. What the match cannot read stays unproven by it: that the Relics stand where they should, and how a boon feels in play. Store upgrades that are not on this branch must keep two rules when they meet these: of two starting ages the later one holds, and a second Town Center at the start gives way to One Heart.
