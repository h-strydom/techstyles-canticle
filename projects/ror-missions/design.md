# How the missions are made

Status: proposal. Of the [merges](#order-of-the-merges), the first is written, and the maps of the second.

```
the player's own AoE1 DE  ->  read  ->  convert  ->  add our mission  ->  a scenario outside the repository
                                          our tables      our triggers, AI and texts
```

## Reading the originals

The build gets the path of an AoE1 DE installation, or of a folder with the same layout. It reads the campaign and text files there, copies none of them, and writes only the finished scenario. It refuses a target inside the repository.

The build knows the SHA-256 of each original, so that a changed file stops it. The reader steps over the original AI by its length and never decodes it. A test proves this with an invented scenario.

## What may be public

| Public | Never in the repository |
|---|---|
| Our code, triggers, mission AIs and texts | Original scenarios and campaigns, whole or in part, also as test files |
| Tables that say which object or terrain becomes which, by number and by name | Finished builds. They hold Microsoft's maps and texts in another form |
| Briefs: single facts such as a count or a place, in our words | The mission texts. The build reads them from the installation |
| Hashes of original files | Pictures, voices and data of the games. [BOR-5](../../standards/borrowed.md#bor-5) allows pictures only for a project that shows them |

Tests make up their own small scenarios. Whether finished missions are offered as a mod again is the owner's choice.

## What comes over from the old converter

It enters piece by piece, rewritten to the standards and without its history ([BOR-4](../../standards/borrowed.md#bor-4)).

| Old part | Decision |
|---|---|
| Reader for campaigns, scenarios and texts, about 400 lines | Comes over first. It read all 61 missions to the last byte. Changed so that it skips the AI |
| Table for terrain and objects | Comes over for what the three maps use. A thing without an entry stops the build |
| Victory conditions into triggers, objective lines | Come over, rewritten. The repair for Tunis (you are not your own enemy) gets a test |
| Putting a mission together, 682 lines | Written new in small parts |
| Campaign screen, intros, voices, mod package | Later, when the campaign is published |
| Its computer players | **Stay out.** Most came from the original plans or from the game's own AI. The owner's own kit for mission AIs also stays out, until it is checked for [other people's ideas](../../standards/opponents.md) |

All of it is one package in this folder, also the AoE1 reader, because no other project needs it ([LAY-5](../../standards/layout.md#lay-5)). [tools/scenarios](../../tools/scenarios/README.md) stays the only place that opens and saves scenarios of AoE2. It grows by what the build needs: header and data set for Return of Rome, players, units and triggers.

## How a mission AI works

Three parts, each with one job:

| Part | Job | Known limits |
|---|---|---|
| **Town script**: our own short AI script, one for each opponent, carried by the scenario | Gather, build, train a fixed army, stop at a fixed size. It gives no order to attack | It builds a building only by the id of its first age ([F-0020](../../research/findings/F-0020-ai-builds-the-first-age-id.md)). A very long rule gives an error |
| **Triggers**: the plan of the brief | Clock, gathering place, road, targets, alarms, messages, winning and losing | Units on an attack-move ignore a closed wall ([F-0014](../../research/findings/F-0014-attack-move-ignores-walls.md)). New units need a free tile each ([F-0005](../../research/findings/F-0005-one-unit-for-each-tile.md), [F-0006](../../research/findings/F-0006-create-object-needs-free-ground.md)). After an upgrade, units keep their old id ([F-0010](../../research/findings/F-0010-upgraded-units-keep-their-id.md)) |
| **Game script (XS)**: only where triggers cannot do it | Orders for single units, such as a retreat when half are dead | No landing from transports ([F-0013](../../research/findings/F-0013-transports-do-not-land-by-order.md)) |

An opponent that sits still has no town script, only triggers. Such a player still sends idle villagers to explore (seen once, fact 140 of the [old findings](../../research/old-findings.md#players-and-victory)), so Babylon's city has none.

**What this cannot do:** react to something that no trigger foresees, land an army, or find another way when its road is closed. That is fine when the player can see it.

**Not known:** whether triggers and a town script can share soldiers. Seven of the eight opponents depend on it, so it is [try 1](tries.md). [This table](tries.md#who-depends-on-what) shows which opponent rests on which try.

**Soldiers are paid for.** An opponent trains with what its villagers gather, so that burning its fields hurts it. A trigger gives units only where a brief says so, and today none does.

**Checks without the game.** For each mission a test asks: does every trigger point at something that exists, can every victory condition become true, and does an opponent build all that a condition waits for? The old project had no such test, and in one mission everyone waits for a Wonder that nobody builds.

## Order of the merges

1. **The reader**, and a command that prints the facts of a mission: players, units, victory. With the decision record for the package. It needs no game, and proves the briefs again.
2. **The maps for tries 1 to 5**, with what `tools/scenarios` needs to write them. Then the tries.
3. **The map of Opening Moves** in Return of Rome, without opponents that act.
4. **Winning and losing**, objectives, and the test above.
5. **The Hattians, then the Hurrians.** This is the first build for the owner to play.
6. **Raid on Babylon**, one opponent at a time.
7. **The Battle of Kadesh**, the same way.
8. **The campaign**: one file, screen, intros.

Merges 1 and 2 can be made at the same time. Each playtest gives a [note](../../standards/templates/playtest-note.md), and its changes come before the next mission.

## How the owner gets a build

An agent puts one scenario file in the playtest folder of [decision 0002](../../standards/decisions/0002-agents-commit-owner-pushes.md), next to the exchange repository. The name holds the mission, `unreviewed` and the commit. A text beside it says what is new and what to look at. The owner copies the file into the game's scenario folder and starts it as a single mission. No mod is needed before merge 8. The same command also builds on the owner's PC.
