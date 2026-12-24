# The goal

**The AI makes you play the game.** It does not have to be perfect or impossible to exploit. To beat it, you have to work for it.

A trick is an exploit when the AI falls apart after something that a half competent player does anyway. The usual example is a palisade: three strong AIs of today stop working behind one. Losing to better play is fine. Losing to one trick, again and again, is not.

This is the owner's description, from many games against today's AIs (2026-12-25).

## What it must handle

Each line becomes a saved situation that every later version must pass ([TST-5](../standards/tests.md#tst-5)). The pass marks are set when the situation is made. They ask for a sensible answer, not for one fixed answer.

### It sees danger

| Situation | What today's AIs do | What we want to see |
|---|---|---|
| 5 archers walk into its woodline, half a tile from the villagers | Nothing, until they shoot | It reacts when they come, not at the first death |
| The archers shoot at the villagers | They run 3 tiles, walk back, run 3 tiles, walk back | They stay away until the danger is gone, work elsewhere, or fight back |
| 4 archers stand on its gold | All its villagers walk there and die | It takes the other gold, or clears this one first |

### It notices that something does not work

| Situation | What today's AIs do | What we want to see |
|---|---|---|
| A palisade closes the way | The army stops, and the AI falls apart | It breaks through, goes around, or does something else that is useful |
| 20 skirmishers wait for its archers | The archers walk in one by one | It gathers first, brings something else, or does not fight there |

### It answers what you do

| Situation | What today's AIs do | What we want to see |
|---|---|---|
| You have camels | It trains cavalry | Something that camels do not beat |

### It uses what it is given

| Situation | What today's AIs do | What we want to see |
|---|---|---|
| A bonus makes a unit 90% cheaper | It still trains 5 of them | It builds its plan on them |
| It gets free upgrades | It never researches them | It takes them |
| Its civilisation is best at cavalry | It builds archers | It plays to its strength, unless you counter it |

## Limits

It sees only what a player can see. Its speed is not limited, but it does not win by absurd control, such as jittering each of 200 units.
