# 0057: Crucible's maps with levels stand beside the old ones, with the amounts of the game's Arabia

Status: proposed
Date: 2026-12-31

## Context

The owner asked for Arabia, Divide, Pit and Black Forest with amounts in levels, and for Arabia as the game has it. A save holds only the seed of a rolled battle, and the map follows from it. A roll may only offer what a match has shown. Our own amounts came from a wiki and a scripting manual, not from the game.

## Decision

- The maps with levels are new kinds (`LAND`), and the three old kinds and their generator stay as they are. A test holds old maps to what they were.
- The amounts and distances come from the random map scripts of the installed game, read as facts and written down in our own form in `crucible/maps/land/amounts.py`. No file of the game and no text of it comes into the repository, and no AI file was opened.
- All maps with levels take their amounts from that one place.
- Hills, Passes and the Treasure pit are features of Divide and Pit after maps of the first game that the owner knows: their shapes are built by our own rules and nothing of that game is in the repository. Passes and the Treasure pit hold most of all four resources.
- A biome is for the look only: it is applied where a map is written or drawn, so it moves nothing. Which animals go with which land is read from the game's script for that.

## Consequences

- There are two generators until a match showed the new maps.
- When the roll changes over, a battle that was stored before gets another map, unless the save then says which kind it was rolled with. That has to be settled before the change.
- A new version of the game can change its Arabia. Nothing notices that.
