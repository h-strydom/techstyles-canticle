# Briefs

A brief says what a mission opponent wants, what it does and what it never does. The AI is built from the brief, and the playtest checks it against the brief. The owner approves a brief before its AI is written.

**What makes a mission opponent good:** you can learn it. It follows a plan, shows what comes, and has a weak side that rewards you for seeing it. It does not have to adapt or be hard to exploit. That is asked of the [computer player](../../../ai/goal.md), not of a mission.

## The form

Each brief has these parts, on half a page:

| Part | What it says |
|---|---|
| From the file | Facts from the original scenario: map, start, victory. Positions are tiles, as (x, y) |
| The table | One column for each opponent. **Only the row *Has* is fact.** All other rows are our proposal |
| Winning and losing | What the file says, and what we add |
| Open doubts | What we do not know. A number such as "try 3" points to [tries.md](../tries.md) |

All times and numbers of soldiers in the proposals are first guesses ([OPP-3](../../../standards/opponents.md#opp-3)). The owner's playtests set them.

The facts come from the fields for players, units, map and victory, and from the objectives and hints that the player sees. `uv run ror-missions facts` prints them. The reader skips the original AI, which lies in the same file, without decoding it ([OPP-2](../../../standards/opponents.md#opp-2)). Stories and hints are retold in our own words.

## Reign of the Hittites

1. [Opening Moves](hittites-1-opening-moves.md)
2. [Raid on Babylon](hittites-2-raid-on-babylon.md)
3. [The Battle of Kadesh](hittites-3-battle-of-kadesh.md)

In all three, every player has a population limit of 50, all opponents are enemies of the player, and by our calculation all can reach the player by land.
