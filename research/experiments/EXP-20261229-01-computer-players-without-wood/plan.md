# EXP-20261229-01: Do the game's computer players cope on a map without trees?

- Searched: tree, wood, market, computer player, bare map
- Found: nothing about a computer player on a map without trees. The Crucible's rule "No trees" starts everybody with 1000 wood, and more comes only from a Market.
- Attempt: 1
- Main measure: whether each computer player reaches the Feudal Age and buys wood at a Market
- Pass: both computer players are in the Feudal Age or later by minute 20, and by minute 30 each has built a Market and either bought wood or still trains units
- Fail: a computer player is still in the Dark Age at minute 20, or has stopped building and training at minute 30 with gold to buy wood
- Undecided: anything else, such as a match that ends before minute 20 or a scenario that does not load
- Stop: at minute 30 of each match, two matches
- Review: not yet

## Method

One person, on the current build, at difficulty Hard and speed Fast. `uv run crucible-look FOLDER --seed 5 --map arabia --enemy Franks --enemy Britons --apart --difficulty hard --global no_trees` writes the first scenario, with FOLDER outside every repository. The second has `--seed 6 --map golden-pit --dial middle=gold`. The commit goes into the results.

The computer players fight each other. The person only watches, with the cheats `marco` and `polo` to see the map, keeps the three villagers out of the way and takes a picture of the timeline and of each town at minutes 10, 20 and 30. The match is saved at the end.

## What we expect

Written before anybody looked. Both reach the Feudal Age, as 1000 wood is more than the way there takes. Whether they buy wood afterwards is the open question. If they do not, the rule favours the person too much.

## Results, to fill

| Match | Player | Feudal Age at | Market at | Bought wood | State at minute 30 |
|---|---|---|---|---|---|
| Arabia | Franks | | | | |
| Arabia | Britons | | | | |
| Golden Pit | Franks | | | | |
| Golden Pit | Britons | | | | |

## Deviations
