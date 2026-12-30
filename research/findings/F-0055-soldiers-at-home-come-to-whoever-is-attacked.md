# F-0055: In Return of Rome a computer player's soldiers at home walk to their attacked comrades despite a move order or its sighted-response numbers

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Seen in matches of 2026-12-30, noted as [try 105](../../projects/ror-missions/tries.md). The Return of Rome missions, Lord of the Euphrates, on Moderate. Except in the first row the match was a copy of the mission with 28 red soldiers at home, towers of the player on the way, and a wave of 4 early on. The general script of red sets `sn-enemy-sighted-response-distance` to 25.

| What was done to those not in the wave | What was seen |
|---|---|
| Nothing (copy "now") | Within 20 tiles of home 20, 17, 10 and then 0 of 28, all gone by 1:57 |
| The distance 12 while a wave leaves and for 60 seconds after (version 982, the mission itself) | At least 16 crossed the ford for a wave of 4. Men stood by the Houses on the north shore until 12:10, when a tower shot at them at 12:15 |
| Also `sn-percent-enemy-sighted-response` 0 while the wave leaves | Within 20 of home 19, 17, 12 and 3. 15 to 17 crossed, 8 Chariot Archers shot from the north shore. At 1:35 all stood; at 1:41 the first rider was at the tower with a life bar, and in the same picture the whole crowd moved |
| That percentage 0 at all times | 21 of 28 at home at 1:50, 7 at 1:58. All moved as soon as the first was hit in the ford |
| A move order to a place behind the town every 2 seconds, from the pick of the wave (`up-target-point`, `action-move`) | The order reached them: 28 of 28 near home at 1:42. The first rider was hit at 1:52, then 18 at 2:04, 3 at 2:13 and 0 at 2:38 |

## Limits

One mission, one build, one match for each way. The number of those who stayed, about 3, was not looked into. A defensive or stand-ground stance is **not tried**: the script of that copy did not run (no wave by 2:41 and none of its chat lines), and why is not known.

## What we do

The missions make no attempt to hold anybody back. A wave of 4 can bring many more.

## Rechecks
