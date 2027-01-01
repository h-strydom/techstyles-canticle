# 0075: The killer of a King is read from who aimed at him

Status: superseded by 0076
Date: 2026-12-31

## Context

[0062](0062-crucible-who-killed-a-king.md) read the killer from the game's counts of kills. In the first match the count did not rise in the tick in which a King was gone, and the report named nobody, though one player alone had killed him. The script can read what each unit and building goes for, and in that match this named the right one.

## Decision

- In a battle for the King the script looks at the units and buildings of one player in each tick. The killer is the one player who went for the King in the last two game seconds. None or several name nobody, as does a player who was already out. Two seconds cover a shot that is still on its way when another takes aim: both are then in reach, and nobody is named.
- The rest of 0062 holds: what the killer of a free for all gets, where the numbers stand, that the bonus is offered only once a written result shows it paid, and that no limit of population passes 500.
- Where the bonus is on and nobody is named, the battle and its result say so.

## Consequences

Two players who attack one King together get nothing, allies too. A King who is converted, falls with a building or dies to wolves has no killer. A shot that flies longer than two seconds after its shooter turned away can leave the later attacker named. That the game gives a script all units of a player at once, and what this costs in a large battle, is not seen: `python -m crucible.king_match` shows the first.
