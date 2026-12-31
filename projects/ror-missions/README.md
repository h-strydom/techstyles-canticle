# ror-missions

The campaigns of Age of Empires: Definitive Edition (AoE1 DE), playable in Return of Rome, rebuilt tile for tile, with new computer opponents.

- **For:** Return of Rome.
- **Belongs here:** what turns an original mission into one for Return of Rome, and our rules documents, triggers and mission AIs.
- **Does not belong here:** files of AoE1 DE, which have [their own folder](../../borrowed/aoe1-de/ORIGIN.md), or a finished build.

**Status:** all 61 missions of the ten campaigns can be saved as scenarios of Return of Rome, with the original map, objects, players, goals and texts. Return of Rome has loaded the three of Reign of the Hittites, in a rehearsal. The opponents of all ten campaigns have scripts of ours where they want something, and all others stand still. Fifteen missions have opponents who land from ships, among them two of Ascent of Egypt and one of Glory of Greece; not all of these landings have been seen in the game. Finished, and built by the install, are Reign of the Hittites, Ascent of Egypt, Glory of Greece, Voices of Babylon and Yamato.

| File | What is in it |
|---|---|
| [rules/](rules/README.md) | One document for each mission: who plays, what is limited, how it is won, and what every opponent does |
| [design.md](design.md) | How a mission is read, built, given an AI and handed to the owner |
| [substitutes.md](substitutes.md) | What differs from the original, how often, and what is doubtful |
| [CHANGELOG.md](CHANGELOG.md) | What a player notices, version by version. `git take` prints the versions since the last one |
| [comfort.md](comfort.md) | What we add for comfort |
| [texts.md](texts.md) | How our missions write their texts |
| [tries.md](tries.md) | What must be tried in the game first |

## Play

On your Windows PC, with Age of Empires II: Definitive Edition, Return of Rome and [uv](https://docs.astral.sh/uv/): close the game, and run `uv run canticle install --all` in the top folder of the repository, or double-click [canticle.cmd](../../canticle.cmd) and choose ([canticle](../../cli/README.md)). It needs no AoE1 DE.

After an update, `git take` does the same by itself ([decision 0020](../../standards/decisions/0020-git-take-installs.md)). It prints what is new, and a version: the number of commits that it holds (`git rev-list --count HEAD`). A report names the version that was played. This lists which commit each one was: `git log --first-parent -40 --format=%h | while read c; do echo "$(git rev-list --count $c) $c"; done`. Run `uv run check --setup` once to get that. When it cannot install, for example while the game runs, it says so, and the update still counts: close the game and run `git take` again.

It builds the finished campaigns and puts each as a mod into your user folder, except those that are [published](#published-campaigns). So far the finished ones are Reign of the Hittites, Ascent of Egypt, Glory of Greece, Voices of Babylon and Yamato. The five Roman campaigns are for testing: install one by name, and `git take` then updates it too. A campaign that is up to date is not built again. What you took out with `remove` stays out: `git take` says so and does not bring it back, until you install by hand. An earlier version that it installed is replaced, and no other mod is touched, also not a copy of ours under another name. A folder of the same name that you unpacked from a zip by hand is taken over, when it holds nothing but files of our mod. It deletes no work of yours: a folder with a file that you added stays, and the command says which. A mod in which you changed a file goes to `mods/canticle-kept`; what the game itself writes into `info.json` does not count. It says how to switch a mod on in the game, which you do once. The first time, uv downloads Python and some libraries.

| To | Type after `uv run canticle` |
|---|---|
| install one campaign, also an unfinished one | `install egypt` |
| take our campaigns out again | `remove --all`, or `remove egypt` |
| see what would happen | add `--dry-run` |
| name the folder of the game, when it is not found | add `--game FOLDER` |
| choose the user folder, by path or number | add `--profile NUMBER` |

A campaign is finished when [screens.json](src/ror_missions/screens.json) says `"finished": true`.

### Published campaigns

[Reign of the Hittites](https://www.ageofempires.com/mods/details/616710/), [Ascent of Egypt](https://www.ageofempires.com/mods/details/616892/), [Glory of Greece](https://www.ageofempires.com/mods/details/636970/), [Voices of Babylon](https://www.ageofempires.com/mods/details/636971/) and [Yamato, Empire of the Rising Sun](https://www.ageofempires.com/mods/details/636972/) are on the mod site: subscribe there and play those ([decision 0040](../../standards/decisions/0040-published-campaigns-are-played-online.md)). `git take` neither builds nor updates it, and it removes nothing. While you still have a local copy, the last line of each take says so and gives the command:

    uv run canticle remove hittites

A copy in which you changed a file moves to `mods/canticle-kept`. To try a version that is not published yet, run `uv run canticle install hittites`. When you are subscribed too, the game then lists the campaign twice, until you remove the local one again.

A newly published campaign is one more entry in [live.json](src/ror_missions/live.json).

## Use

You need no AoE1 DE: the missions stand in [borrowed/aoe1-de](../../borrowed/aoe1-de/ORIGIN.md), and the commands find them there. Run them in the top folder of the repository, after `uv sync --all-packages`. INSTALLATION is the folder of an installed AoE1 DE, the one with `Content` in it. `tree`, `footprints` and `keep` need it. The others read the missions from it when you say `--from INSTALLATION`.

| Command | What it does |
|---|---|
| `uv run ror-missions list` | Reads every mission to the last byte, and prints a line with its size, players and SHA-256 |
| `uv run ror-missions facts hittites 1` | Prints the players, objects, map and victory of one mission |
| `uv run ror-missions convert FOLDER` | Saves every mission as a scenario of Return of Rome, reads it back and compares it with the original. `--campaign hittites` takes one campaign, `--original` leaves our comfort out. Beside each scenario stands a text with its differences. All 61 take about two and a half minutes |
| `uv run ror-missions campaign hittites GAME FOLDER` | Makes a mod in FOLDER with the campaign, its screen, and an intro with the narrator's voice for each mission. GAME is the folder of the installed AoE2 DE. Copy the mod into `mods/local` of your user folder, switch it on in the game under Mods, and start the game again. It is then under Single Player, Campaigns, Custom Campaigns. Each of the ten campaigns has a screen, and [a rehearsal](tries.md#what-the-rehearsal-showed) loaded that of Reign of the Hittites |
| `uv run ror-missions wording GAME FOLDER` | Makes the [test of formatted text](../../research/experiments/EXP-20261226-01-formatted-text-in-the-game/plan.md): a mod with a campaign for Return of Rome, one for AoE2 DE, and two scenarios of AoE2 DE. GAME is as for `campaign` |
| `uv run ror-missions goals FOLDER` | Saves the [test of the forms of objectives](../../research/experiments/EXP-20261227-01-forms-of-objectives/plan.md) as a scenario for Return of Rome and one for AoE2 DE |
| `uv run ror-missions counts GAME` | Counts the tags, breaks, lists and lengths of the texts of the game, and prints no text. It makes the numbers of [F-0042](../../research/findings/F-0042-the-makers-format-text-only-in-some-places.md), and takes about five minutes |
| `uv run ror-missions listen RECORDING SECOND THIRD LEFT` | Says from a WAV of the game's sound whether the sound of the [test's](../../research/experiments/EXP-20261226-01-formatted-text-in-the-game/plan.md) three slides goes on, starts again or stops. Without the times it says only whether the WAV holds sound |
| `uv run ror-missions compare FOLDER` | Compares scenarios that are there already, with the same names. So a file that the game has saved again can be compared too, as long as its version is 1.59 |
| `uv run ror-missions rules projects/ror-missions/rules` | Writes these facts into the [rules](rules/README.md). With `--check` it only compares |
| `uv run ror-missions tree INSTALLATION projects/ror-missions/src/ror_missions/original_tree.json` | Writes the technology tree of the original, which the rules use. With `--check` it only compares |
| `uv run ror-missions game-tree DATA projects/ror-missions/src/ror_missions/tree.json` | Writes the technology tree of Return of Rome, which the limits use. DATA is `modes/Pompeii/resources/_common/dat/empires2_x2_p1.dat` of the installed game. With `--check` it only compares |
| `uv run ror-missions footprints INSTALLATION DATA projects/ror-missions/src/ror_missions/footprints.json` | Writes what stands in the way in both games. It has to run again when the table of the conversion changes |
| `uv run ror-missions keep INSTALLATION borrowed/aoe1-de` | Makes that folder from an installed game, without anything of its AI. It is needed again only when the form changes, or `screens.json` asks for another figure in a pin |
| `uv run ror-missions suite FOLDER` | Saves the large maps with all our [tests of Return of Rome](tries.md). `--test NAME` saves one test alone. It never writes over a file |

The reader steps over the mission's own AI by its length, and prints no text of the game except the names of players and missions. To play the map of a try, copy it into the folder `modes/Pompeii/resources/_common/scenario` of your user folder. On Windows that is `Games/Age of Empires 2 DE/` and a long number, in your home folder. Return of Rome does not look into `resources/_common/scenario`, where AoE2 DE has its own. In the game, choose Return of Rome, Single Player and Skirmish, set Game Mode to Custom Scenario, and pick the map under Set Scenario.

Every object that a player owns has a name. Some scenery shows as a number. The exit code is 0 when all went well, and 2 when a file cannot be read, found or saved.

On 2026-12-25 it read all 61 missions of the ten campaigns, and what it keeps, except the terrain, was the same as in the owner's older reader.

## The first campaign: Reign of the Hittites

The old converter could make all ten campaigns, 61 missions. These three came closest. The numbers were read from the original files on 2026-12-25.

| | Reign of the Hittites | The First Punic War | Ave Caesar |
|---|---|---|---|
| Missions | 3 | 3 | 4 |
| Largest map | 144 x 144 | 200 x 200 | 200 x 200 |
| Computer players | 2, 4, 2 | 2, 2, 3 | 3, 4, 4, 2 |
| An opponent without villagers, so probably one that sits still | the walled city of Babylon | the guard of the consul | Vercingetorix in Alesia |
| An opponent that must build | the Re Division has no house, and the Hurrians have no soldier | no clear case | no clear case |
| An opponent that needs transports | **none**: by our calculation, all can walk to the player | the Romans at Mylae, who live across the sea | pirates on islands in mission 1, and three British tribes in mission 2 |
| Known faults of the old version | none reported | Tunis did not end. Repaired in the old code, never published | none reported |
| What else makes it hard | four opponents in mission 2 | fleets in missions 2 and 3 | a hero who may not die in all four, and a start with one unit in mission 1 |

We take **Reign of the Hittites**:

1. It is small, and none of its missions is known to have a fault.
2. It has eight opponents in different situations: a weak people without soldiers, growing towns, a garrison that cannot grow, and an army that starts without houses.
3. All its objectives use conditions that Return of Rome has. How the War Chest behaves is [try 4](tries.md).
4. It leaves out transports. They are the least certain part ([F-0013](../../research/findings/F-0013-transports-do-not-land-by-order.md)), and should not hold up the first missions. The Punic War or Ave Caesar can bring them next.

"None reported" is weak. No record says that anyone played these three missions to the end in the old version.
