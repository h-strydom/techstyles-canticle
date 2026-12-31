# F-0057: In Return of Rome a trigger that changes a player's resource 50, even to 0, shows him what his ally sees

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

Seen on 2026-12-31, noted as [try 122](../../projects/ror-missions/tries.md). The person started in the Stone Age. A trigger set his own resource 50 to 0 at 0:20: both allies were dark at 0:14 and lit at 0:41. With -1 or 1 the sight was shared too. The same change of an ally's resource 50 showed nothing. The effect Set Player Visibility changed nothing either way.

## Limits

One build, one session. Why a change to 0 does this is not known. Not tried: a change of resource 50 by a script.

## What we do

No trigger of a mission touches resource 50.

## Rechecks
