# F-0032: In AoE2 DE, the tree pages that the game shows and its data file disagree about five technologies, for nine civilizations

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

`uv run techtree compare` walked the data file (`empires2_x2_p1.dat`, SHA-256 `d0aefd92428e2215d6f4d9b1d544901e6f171e19183f9e0b88218de5153a337f`) for all 62 civilizations on 2026-12-25, and compared the result with the 10742 entries of the tree pages (`CivTechTrees`). It found no other difference. It only looks at whether a civilization can have something, and not at ages, places or costs. Two things with the same name count as one, and what a page does not name at all is not counted.

| Technology | The page has it, the data not | The data has it, the page not |
|---|---|---|
| Guilds (15) | Japanese, Bulgarians | Malay |
| Sappers (321) | Franks, Saracens, Bulgarians, Shu | Gurjaras |
| Fervor (252) | | Mapuche |
| Herbal Medicine (441) | | Shu |
| Incendiaries (910) | Jurchens | |

The public data of the project [aoe2techtree](https://github.com/SiegeEngineers/aoe2techtree), as of 2026-10-27, says the same as the pages in all of them. It has no Maya and Inca under these names, and no civilizations of the antiquity.

## Limits

A reading of files. Nobody looked in the game which of the two is right. The data file is what the game plays with, so it is the better guess. [EXP-20261225-10](../experiments/EXP-20261225-10-the-tree-in-the-game/plan.md) tries two of the civilizations.

## Rechecks
