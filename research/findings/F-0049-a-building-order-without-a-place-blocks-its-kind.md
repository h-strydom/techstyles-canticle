# F-0049: In Return of Rome a script's building order that gets no place blocks `can-build` of its kind until `up-reset-placement`

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-12-27 in matches of the mission [Naval Warfare](../../projects/ror-missions/rules/ascent-of-egypt/10-naval-warfare.md) on Moderate, printed by a copy of the computer player's script.

- From about minute 10 to 22 he stood at 40 people with 9 Houses and a Town Center, with wood enough (1686 at 18:00). The limit of the map is 200. No tenth House was begun.
- From about 10:30: `can-build` for a House 0, `up-pending-placement` 1, `up-pending-objects < 1` still true, so the order did not count as pending. `can-build` of an Archery Range stayed 1.
- At 12:00 the copy ran `up-reset-placement` for the House. At the next print, within 20 seconds, `can-build` was 1, nothing waited, and 10 Houses stood or were begun.
- It hung again from about 12:30 until a second reset at 13:30, after which an 11th House came, and again from 14:40.
- A town size of 40 in place of 20 or 25, a build order without conditions and a named place brought no House by themselves.

A second match with the rule of our scripts (reset after 30 seconds of waiting without a break, each kind by itself):

- The tenth House came at 12:00, after four resets in a row had brought none. No eleventh came up to 19:46, with a reset every 30 seconds. He stood at 44 people, against 40 without the rule.
- A Government Center and a Temple (both 3 by 3 tiles) waited from the first seconds, were reset every 30 seconds up to 19:38, and never came.

So the reset is needed, because without it nothing further was ordered, but it is not the cure: he finds no place. The size of the town is not the cause either (seen in later matches of the same day).

An order that has its place does not count as waiting while a villager walks to it. A Storage Pit ordered with `up-build` at a point 55 tiles away: `up-pending-placement` 1 at second 10 only, and from second 15 on 0, with `up-pending-objects` 1, until it stood between seconds 92 and 97. A near one (12 tiles) was the same, and Houses ordered with `build` showed the same pattern. So the rule of 30 seconds does not take back an order that a villager is on his way to.

In Naval Warfare the orders hung for lack of free land. A Government Center or a Temple came within about 2 minutes once something near the town was taken away: all nature within 25 tiles, his walls, his far buildings or all his other buildings. With nothing taken away neither came. On open grass with our settings all six kinds tried stood by 1:23, so orders of one kind did not block another.

**What to do instead:** look at `up-pending-placement`, not at the pending objects, and reset an order that has waited for a while. Our scripts do it after 30 seconds ([placement.py](../../projects/ror-missions/src/ror_missions/placement.py)).

## Limits

One mission, one civilization, and the House only. Which things take the land that the game would use is not fully known. The third reset brought no House within 51 seconds, when he was 2 people short of the room that the rule for Houses wants. AoE2 DE was not looked at.

## Rechecks
