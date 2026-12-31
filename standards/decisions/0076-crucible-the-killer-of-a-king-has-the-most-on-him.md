# 0076: The killer of a King is who has the most on him

Status: accepted
Date: 2026-12-31

## Context

[0075](0075-crucible-the-killer-of-a-king-is-who-aimed-at-him.md) named nobody when several players aimed at a King. In a free for all several at one King is the usual case, so the bonus would have been withheld just when it is exciting.

## Decision

- In a battle for the King the script counts, one player in each tick, how many of his units and buildings go for each other King. The game counts no kill in the tick in which a King is gone, as a match showed.
- The killer is the player with the most on the King in the last two game seconds, an ally like anyone else. At an exact tie, or where nobody was on him, nobody is named, as for a player who was already out. Two seconds let a shot that is still on its way count.
- The rest of [0062](0062-crucible-who-killed-a-king.md) holds: what the killer of a free for all gets, where the numbers stand, that the bonus is offered only once a written result shows it paid, and that no limit of population passes 500. Where the bonus is on and nobody is named, the battle and its result say so.

## Consequences

The bonus goes to the larger force, not to who struck last. A King who is converted, falls with a building or dies to wolves has no killer. A shot that flies longer than two seconds after its shooter turned away is not counted. That the game gives a script all units of a player at once, and what this costs in a large battle, is not seen: `python -m crucible.king_match` shows the first.
