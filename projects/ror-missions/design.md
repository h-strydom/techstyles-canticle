# How the missions are made

Status: accepted for the points of [decision 0015](../../standards/decisions/0015-the-missions-are-a-faithful-reconstruction.md). The layouts of all 61 missions are built and compared. The rest is planned.

```
AoE1 DE  ->  read  ->  layout  ->  victory and triggers  ->  an AI for each computer player  ->  campaign file
                    fixed tables                         our general AI script and settings     pictures, texts, voices
```

All ten campaigns go this way. Reign of the Hittites is the first one finished for playing.

## What the owner decided on 2026-12-25

- **AoE1 DE is the only reference.** We rebuild its campaigns, and do not look at what Return of Rome ships.
- **Tile for tile.** Every tile and every object stands where it stood. Nothing is moved, thinned out or tidied.
- **No balance changes.** Comfort comes on top, as one short list that is the same everywhere: [comfort.md](comfort.md).
- **No game script (XS).** Only triggers and our own AI scripts.
- **The computer players are semi competent.** They gather, build and attack, do not sit still and do not get stuck.

## The layout

`convert` makes a scenario from each mission: terrain, heights, objects, players with their age, stocks, limits and stances. Every computer player carries our script that gives no order, so nothing acts yet. How the mission is won comes with the next merge.

- One table, [conversion.json](src/ror_missions/conversion.json), says what each terrain and object becomes. The same thing always becomes the same thing. A thing that the table does not know stops the mission.
- The table comes from the owner's older converter. Three habits of it are gone: it took stray road tiles out, it left out rocks, paths, cracks and flares, and it gave a tree in a forest the look of the ground under it.
- After saving, `convert` reads the file back with [a reader of its own](src/ror_missions/written.py), which does not use the library that wrote it. It compares every tile, height, object and player with the original. Position, height and direction must be equal to the last bit.
- Each scenario gets a text file beside it with its exceptions, substitutes and comfort. One difference that is not in it is an error.

[substitutes.md](substitutes.md) lists all exceptions and substitutes, and which ones the owner should judge by a picture.

**Not proven:** what the game does when it loads such a map. It may refuse an object on a blocked tile, or change slopes and shores. The first try on the game host saves the map again, and `compare` reads that file too.

## Reading the originals

INSTALLATION is any folder with the layout of an installed AoE1 DE. Needed today: `Content/Campaigns/*.aoecpn`, ten files. For texts, pictures and voices also the English string table, `Data/campaigns.json`, `Assets/UI/images/maps/`, `Assets/UI/backdrops/` and `Content/Voice Over/en/`.

The reader steps over the original AI by its length and never decodes it. `convert` refuses a target inside a repository. What of the game's files enters this repository is decided with the merge that brings them.

## What comes over from the old converter

It enters piece by piece, rewritten to the standards and without its history ([BOR-4](../../standards/borrowed.md#bor-4)).

| Old part | Decision |
|---|---|
| Reader for campaigns and scenarios | **Done.** Changed so that it skips the AI |
| Table for terrain and objects | **Done** for all 61 missions |
| Victory conditions into triggers, objective lines | Come over, rewritten. The repair for Tunis (you are not your own enemy) gets a test |
| Its real fixes for single missions | Come over one by one, each with its reason |
| Its own changes: new disables, extra fleets, stances and populations | **Stay out.** They depart from the original |
| Campaign screen, intros, voices, mod package | Come over, rewritten. The place of each mission on the screen is the owner's own work |
| Its computer players | **Stay out.** Most came from the original plans or from the game's own AI. The owner's own kit for mission AIs also stays out, until it is checked for [other people's ideas](../../standards/opponents.md) |

All of it is one package in this folder, also the AoE1 reader, because no other project needs it ([LAY-5](../../standards/layout.md#lay-5)). [tools/scenarios](../../tools/scenarios/README.md) stays the only place that opens and saves scenarios of AoE2. It grows by what the build needs: header and data set for Return of Rome, players, units and triggers.

## How a mission AI works

One general mission AI of ours, with a few settings for each opponent: its goal, its first attack, the size and time of its waves, and what it never does. The settings come from the rules document of the mission. 147 single AIs would be too many to keep right.

| Part | Job | Known limits |
|---|---|---|
| **AI script**: ours, carried by the scenario | Gather, build, train, and defend | It builds a building only by the id of its first age ([F-0020](../../research/findings/F-0020-ai-builds-the-first-age-id.md)). A very long rule gives an error |
| **Triggers** | Clock, waves, targets, alarms, messages, winning and losing | Units on an attack-move ignore a closed wall ([F-0014](../../research/findings/F-0014-attack-move-ignores-walls.md)). New units need a free tile each ([F-0005](../../research/findings/F-0005-one-unit-for-each-tile.md), [F-0006](../../research/findings/F-0006-create-object-needs-free-ground.md)). After an upgrade, units keep their old id ([F-0010](../../research/findings/F-0010-upgraded-units-keep-their-id.md)) |

A player who sat still in the original gets only triggers and a script without orders.

**Not known:** whether triggers and an AI script can share soldiers. That is [try 1](tries.md). If not, the AI script leads the attacks itself.

**What this cannot do:** land an army from transports ([F-0013](../../research/findings/F-0013-transports-do-not-land-by-order.md)). Missions on islands need a try of their own, whether a computer player with our script lands by itself.

**Checks without the game.** For each mission a test asks: does every trigger point at something that exists, can every victory condition become true, and does an opponent build all that a condition waits for? The old project had no such test, and in one mission everyone waits for a Wonder that nobody builds.

## Order of the merges

1. **Done:** the reader, `facts`, and the maps for the tries.
2. **The layouts of all 61**, with the comparison.
3. **The files of AoE1 DE that a build needs**, with the decision about them.
4. **Victory, defeat and texts** for all 61, and the test above.
5. **The general mission AI**, first in Reign of the Hittites. This is the first build for the owner to play.
6. **The campaign file** with screen, intros and voices.
7. The other nine campaigns, one after the other.

Each playtest gives a [note](../../standards/templates/playtest-note.md), and its changes come before the next mission.

## How the owner gets a build

An agent puts one scenario file in the playtest folder of [decision 0002](../../standards/decisions/0002-agents-commit-owner-pushes.md), next to the exchange repository. The name holds the mission, `unreviewed` and the commit. A text beside it says what is new and what to look at. The owner copies the file into the game's scenario folder and starts it as a single mission. No mod is needed before the campaign file. The same command also builds on the owner's PC.
