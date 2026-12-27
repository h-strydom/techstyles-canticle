# F-0048: In Return of Rome a script's `unit-type-count` of one unit id counts the whole upgrade line of that unit

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-12-27 in one match of the mission [Naval Warfare](../../projects/ror-missions/rules/ascent-of-egypt/10-naval-warfare.md) on Moderate, read from the script itself.

| When | On the map | Id that was counted | Count |
|---|---|---|---|
| 0:30 | 2 Scout Ships, no upgrade | 539 (Scout Ship) | 2 |
| 0:30 | the same | 21 (War Galley) | 2 |
| 0:30 | the same | 442 (Trireme) | 2 |
| 1:42 | 1 Clubman | 281 (Clubman) | 1 |
| 1:42 | the same | 531 (its later form) | 1 |

`unit-type-count` and `unit-type-count-total` gave the same. At 23:21 two ships looked like War Galleys, and 539 still counted 3.

A second test map the same day ([try 33](../../projects/ror-missions/tries.md)), one player, nothing researched, all units placed together. Each id was placed in another number, so a sum shows which ids it holds. Every id of a line gave the sum of the line.

| Line, with the number placed of each id | Count by each of its ids |
|---|---|
| Clubman 281 (1), Axeman 531 (2) | 3 |
| Short Swordsman 74 (4), Broad 75 (8), Long 77 (16) | 28 |
| Bowman 4 (1) | 1 |
| Improved Bowman 24 (2), Composite 492 (4) | 6 |
| Hoplite 93 (1), Phalanx 358 (2), Centurion 359 (4) | 7 |
| Cavalry 38 (1), Heavy Cavalry 283 (2), Cataphract 569 (4) | 7 |
| Scout 448 (8) | 8 |
| Chariot 1370 (1), Scythe Chariot 1372 (4) | 5 |
| Chariot Archer 5 (2) | 2 |
| Horse Archer 39 (1), Heavy Horse Archer 474 (2) | 3 |
| Stone Thrower 280 (1), Catapult 550 (2), Heavy Catapult 588 (4) | 7 |
| Ballista 279 (8), Helepolis 542 (16) | 24 |
| War Elephant 1132 (1), Armored Elephant 1134 (4) | 5 |
| Elephant Archer 873 (2) | 2 |
| Slinger 7 (3) | 3 |
| Camel Rider 329 (5) | 5 |
| Scout Ship 539 (1), War Galley 21 (2), Trireme 442 (4) | 7 |
| Catapult Trireme 420 (8) | 8 |
| Fishing Boat 13 (1), Fishing Ship 15 (2) | 3 |
| Light Transport 545 (4), Heavy Transport 37 (8) | 12 |
| Trade Boat 17 (16) | 16 |

`up-find-local` with the same ids found only those of that very id, never the rest of the line.

These are the lines that the upgrades of the game's data give (`tree.json`).

Our scripts had added the count of each later form to that of the first. So 3 Scout Ships read as 9 of 7 wanted, and no more were trained from minute 3 to minute 17, with wood and room to spare.

**What to do instead:** count one id of each line, the first one, and add up only different lines. To find units, name every form.

## Limits

One map each. Fire Galley, Legion, Juggernaught and Merchant Ship were not placed. Triggers and AoE2 DE were not looked at.

## Rechecks
