# 0081: The killer of a King is who killed the most of his

Status: accepted
Date: 2027-01-02

## Context

[0076](0076-crucible-the-killer-of-a-king-has-the-most-on-him.md) asked the game, in every tick, whom each unit of a player goes for. Two battles for the King froze for good with that script, at 19:50 and 36:50, and one ran to its end. An earlier battle froze without it, so it is a suspect and not proven.

## Decision

- The script of a battle asks nothing of single units. It reads the counts that the game keeps of who killed and razed whose, one player in each tick.
- The killer of a King is the player who killed and razed the most of his side in the last fight. A fight is over after 60 game seconds without a kill. Where nobody fought him of late, the whole match counts.
- The rest of 0076 holds: an ally counts like anyone else, and at a tie, or where nobody ever killed anything of his, nobody is named.

## Consequences

A single shot at a King no longer makes a killer of someone who did not fight him, and wolves may leave the King to who fought him last. What the killer gets is paid as before, which a match showed. That the right one is named by this rule is shown by no match yet: the next free for all for the King, or `python -m crucible.king_match`, does. Should a battle freeze again, this suspect is cleared.
