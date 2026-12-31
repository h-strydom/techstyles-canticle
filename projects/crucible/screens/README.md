# The screens of Crucible

The home page with the saves, the choice of a civilization for a new game, the Grand Melee, Your Civs, the Store, and Crucible's own parts on top of [the shared ones](../../../tools/interface/README.md): the three kinds of modifier, rewards, rarity, slots, marks, maps and shields.

The screens reach the core only through `src/door.ts`. What arrives is checked against `src/values.ts`, which is made from the core. `uv run pages` builds them.

A picture of the game that is not in `borrowed/game-art/` is drawn by the part itself. `interface-art` names all that the Grand Melee shows.

- **Belongs here:** what speaks Crucible's words, its colours in [src/tokens.css](src/tokens.css), and its entries in [src/catalogue](src/catalogue/).
- **Does not belong here:** a rule of the game. A part gets its names, numbers and pictures from whoever uses it.

`uv run catalogue` shows these parts and the shared ones on one page.
