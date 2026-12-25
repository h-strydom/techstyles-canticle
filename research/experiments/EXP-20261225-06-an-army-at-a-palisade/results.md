# EXP-20261225-06: Yes, ten men-at-arms need help at a closed palisade, and the order to attack the closest piece was enough in 38 of 40 rooms

- Status: accepted
- Outcome: pass
- Plan: 35091ffb52d9a8d46354d271819ef5042faeda6e
- Findings: [F-0034](../../findings/F-0034-attack-move-stops-at-a-closed-palisade.md), [F-0035](../../findings/F-0035-attacking-one-piece-opens-a-palisade.md), [F-0036](../../findings/F-0036-soldiers-go-around-to-a-gap.md)

## Result

Four matches were played and four count. No piece was missing and no soldier died. The pass is **exactly on the mark** at speed 2: 18 rooms with the rule were needed there, and it was 18.

| Rooms with a soldier inside in 120 s | Speed 2, of 20 | 95% range | Speed 8, of 20 | 95% range | Needed |
|---|---|---|---|---|---|
| without the rule | 1 | 0 to 25% | 0 | 0 to 17% | at most 2 |
| with the rule | 18 | 68 to 99% | 20 | 83 to 100% | at least 18 |
| with a gap, of 8 | 8 | 63 to 100% | 8 | 63 to 100% | at least 7 |

The ranges are exact, and only right if the rooms do not influence each other. They do to a part: the two rounds of a match use the same places on the map, and often went the same way.

- **The two rooms that failed with the rule** are the same place on the map and the same direction, in the two rounds of match 2 at speed 2. The soldiers stood at the palisade from second 20 on and damaged nothing. The rule gave no order at all, because in each 5 seconds one of them had moved by a tile. So the order to attack a piece did not fail. The way to see that an army is stuck did.
- **In the 38 other rooms** the rule gave one order, one piece fell, and the first soldier was inside after 27 to 58 seconds.
- **Without the rule** the soldiers stood at the palisade. In two rooms, again one place in both rounds, they began to damage something after 77 and 86 seconds, and in one of these a soldier was inside after 115. We do not know why.
- **With a gap** on the far side the first soldier was inside after 29 to 35 seconds in all 16 rooms. In 14 of them that was before any damage.

**Checks before:** in a trial at speed 2, soldiers on an attack-move fought an enemy beside their way in 4 of 4 rooms, and on a plain move walked past in 4 of 4. One soldier never got to the middle of a closed square, in 4 of 4.

An independent reviewer calculated all numbers again from the raw files on 2026-12-25, with a script of its own, and got the same.
