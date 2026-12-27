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

So the reset is needed, because without it nothing further was ordered, but it is not the cure: he finds no place. Why is not known. A town size of 40 was only tried while an order already waited, so it is not ruled out.

**What to do instead:** look at `up-pending-placement`, not at the pending objects, and reset an order that has waited for a while. Our scripts do it after 30 seconds ([placement.py](../../projects/ror-missions/src/ror_missions/placement.py)).

## Limits

One mission, one civilization, and the House only. Why no place was found is not known. The third reset brought no House within 51 seconds, when he was 2 people short of the room that the rule for Houses wants. AoE2 DE was not looked at.

## Rechecks
