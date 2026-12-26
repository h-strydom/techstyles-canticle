# EXP-20261226-01: Which formatting does the game show in each place where a mission has a text?

- Searched: text, format, colour, tag, bold, slide, intro, objective, hint, instruction, line break, length
- Found: [F-0004](../../findings/F-0004-instructions-do-not-show-in-a-campaign.md) says that the instructions do not show before a campaign mission, and nothing about their form. [F-0042](../../findings/F-0042-the-makers-format-text-only-in-some-places.md) says what the makers write, not what the game shows. Fact 14 of the [old findings](../../old-findings.md) is about the fade and the place of intro text.
- Attempt: 1
- Main measure: for each game apart, how many cells of its table are filled from a picture
- Pass: given for each game apart. Return of Rome passes when all cells of the columns colour start, colour middle and line feed of its table are filled, and both controls hold there: a colour tag at the start of a trigger message colours it, and a line feed breaks a line in the hints. AoE2 DE passes by the same rule on its own table
- Fail: for a game, a control does not hold there. Then the test or our way to write the files is wrong, and no cell of that game counts before that is found
- Undecided: anything else
- Stop: after the steps below, and at most 28 minutes with the game on for Return of Rome and 18 for AoE2 DE, loading, restarts and the change of mode counted
- Review: not passed yet. A first look by an independent agent on 2026-12-26, before any reading, stopped it: cells without a text, AoE2 DE half covered, one bad tag able to spoil a panel, no slides for our long intros, one time limit for both games. The plan and the test were changed for each. Nobody has looked again

## Method

One person or one runner, on the current build, in English, with sound that the one who looks can hear. Game speed Normal (1.7). No cheats.

**Files.** `uv run ror-missions wording GAME FOLDER` makes them, with GAME the folder of the installed AoE2 DE and FOLDER outside every repository. The texts stand in [wording/](../../../projects/ror-missions/src/ror_missions/wording/forms.py). The commit goes into the results. A test checks that every cell of the two tables below has a text in these files.

- `Canticle Text Test`, a mod with a campaign of three missions for Return of Rome: `1. Clean`, `2. Colour first`, `3. Risky`.
- `Canticle Text Test AoE2`, a mod with a campaign of two missions for AoE2 DE: `1. Clean`, `2. Colour first`. Its two scenarios also lie beside it, `canticle-text-test-aoe2-clean.aoe2scenario` and `-colour`, in case the campaign does not load.

One bad tag may spoil all that stands behind it. So the texts are of three kinds, each in a scenario of its own: closed tags that the makers use (clean), a colour tag at the start of every text (colour first), and what is invented or not closed (risky). Risky comes last, with the unclosed tags at its end.

Each line starts with a label such as `C2 red:`, which holds no tag. So a picture shows by itself what worked: the word looks different and its tag is gone, or the tag stands there as letters. A ruler says after each 50 letters how long it is up to there, the stories say it in brackets, and tall texts number their lines.

| Group | What it tries | Kind |
|---|---|---|
| C | 8 colour tags in the middle of a line, `<DEFAULT>` | clean |
| S | `<b>`, `<i>`, both, colour with bold | clean |
| N | line feed, the two letters `\n`, empty line, spaces, tab | clean |
| L | `+ `, `- `, `•`, numbers, indent | clean |
| V, E | a variable by name, ō é and other scripts, quotes, dashes | clean |
| M, H | markdown, `* `, HTML, `<br>`, return, hex colour, entities, unknown and other colour names | risky |
| I | `<cost>` and other tags of unit pages, guessed icon tags, symbols, private glyphs, other forms of variables | risky |
| U | tags that are not closed | risky, last |
| story | 450, 800, 1500, 2500 and 3700 letters in our own box for intro text, with a title, paragraphs and a list, as our intros are. AoE2 DE has 450, 1500 and 3700 | slides |
| show | three slides of 12 seconds over one sound of 48 seconds, which goes up a tone every 4 seconds | slides, Return of Rome |

## What we expect

Written before anybody looked. "file" means that the makers do this ([F-0042](../../findings/F-0042-the-makers-format-text-only-in-some-places.md)), so it is likely. All else is a guess.

| Place | Colour tag at the start | Colour tag in the middle | `<b>` `<i>` | Line feed | Two letters `\n` | Longest seen whole |
|---|---|---|---|---|---|---|
| Instructions | letters | letters | letters | breaks (file) | letters | scrolls, 1000 or more |
| Hints | letters | letters | letters | breaks (file) | letters | scrolls, 1482 or more |
| Scouts | letters | letters | letters | breaks (file) | letters | scrolls, 1819 or more |
| History | letters | letters | letters | breaks (file) | letters | scrolls, 1000 or more |
| Victory, loss | letters | letters | letters | breaks | letters | about 1100 |
| Objective in the panel | letters | letters | letters | breaks (file) | letters | 499 or more |
| Objective on the screen | letters | letters | letters | breaks | letters | cut or wrapped after about 130 |
| Trigger message | colours all (file) | letters | letters | breaks | letters | 322 or more, wraps |
| Chat | colours all (file) | letters | letters | breaks | letters | about 150, then cut |
| Timer | colours all (file) | letters | letters | one line | letters | about 70 |
| Name of a player | letters | letters | letters | one line | letters | about 30 |
| Name of an object | letters | letters | letters | one line | letters | about 30 |
| Names on the campaign screen | letters | letters | letters | one line | letters | cut after about 40 |
| Slide before and after | letters | letters | letters | breaks | letters | what fits in `TextRect`, the rest cut |

The colour in the middle of a text is the least sure. The [UGC guide](https://ugc.aoe2.rocks/scenarios/triggers/effects/effects/) says for Display Instructions, Send Chat and Display Timer that the message must begin with the colour tag.

| Also expected | Guess |
|---|---|
| Lists with `•`, `- `, `+ `, `* `, numbers | shown as written, in every place with line breaks |
| `+ ` in front of an objective | a mark in place of the plus ([Steam, 2020](https://steamcommunity.com/app/813780/discussions/0/1743392703800650386/)) |
| Markdown and HTML | shown as letters |
| `<cost>`, `<hp>` and icon tags | letters or nothing, no icon |
| Variables | replaced in objectives (file), letters on slides and in panels |
| é, ō, quotes, dashes | right everywhere |
| Greek, Cyrillic, Japanese | right or empty boxes: not known |
| Emoji, private glyphs | empty boxes |
| `Font` of a slide | red letters |
| A slide with `Duration` 12 | goes on by itself |
| One sound over three slides | plays on over the change of the slide, by hand and by itself |
| A story of 800 letters in our box | all of it |
| Stories of 1500, 2500 and 3700 letters | cut at the end of the box, somewhere above 1500 |

Others say: colour tags do not work in objectives ([forum, 2021](https://forums.ageofempires.com/t/ingame-objectives-cannot-be-colored/138068)), against a [Steam post of 2020](https://steamcommunity.com/app/813780/discussions/0/1743392703800650386/) that puts them there. The [UGC guide](https://ugc.aoe2.rocks/scenarios/triggers/effects/effects/) says that the description of an object replaces `<cost>`, `<hp>` and others, and that a timer replaces `%d`. We found no public source about slides.

## Steps and pictures

Take each picture of the whole screen. Name it by the step, such as `R3-hints-top.png`. The most important comes first: when the time is over, stop where you are.

Before: copy the two folders `Canticle Text Test` and `Canticle Text Test AoE2` into `mods/local` of the user folder, switch both on under Mods, and start the game again.

In the map, the person has a Barracks, a Stable and a Market in a row, and six houses. Deleting a building means: click it, press Delete.

- **Barracks:** starts the messages, the chat and the timers.
- **Stable:** wins, so the victory text and the slides after the mission follow.
- **Market:** loses, so the loss text follows.
- **The houses to click for their names** are all six Houses, whose names start with H1 to H6.

### Return of Rome: slides, hints and instructions

| Step | Do | Pictures | Minutes |
|---|---|---|---|
| R0 | Copy, switch on, restart, change to Return of Rome | none | 3 |
| R1 | Single Player, Campaigns, Custom Campaigns, the campaign | the screen, each mission name with the mouse on it | 1 |
| R2 | Start `1. Clean`. Go through the intro | each of the 13 slides, the 5 stories first | 2.5 |
| R3 | Open Objectives: the hints, then the instructions, then every other tab | each tab: top, every further page, end | 3 |
| R4 | Delete the Stable | victory text, the 3 slides after it | 1 |
| R5 | Start `2. Colour first`. Go on by hand, about each 3 seconds, and listen | 3 slides. Write down what the tone did | 1 |
| R6 | Its tabs, top and end. Delete the Market | the tabs, the loss text | 2 |
| R7 | Start `2. Colour first` again. Do not touch the slides, and listen | when each slide goes on, and what the tone did | 1 |

### Return of Rome: objectives and messages

| Step | Do | Pictures | Minutes |
|---|---|---|---|
| R8 | Still in mission 2: the objectives on the screen and in the panel. Open and close the score list (F4) and Diplomacy | objectives, both lists | 1 |
| R9 | Click H1 to H6 | each name | 0.5 |
| R10 | Close the score list. Delete the Barracks. 4 messages follow, one each 20 seconds of the game | each message with chat and timers, the chat log at the end | 1.5 |
| R11 | Delete the Stable | victory text, the slide after mission 2 | 0.5 |
| R12 | Start `1. Clean` again, skip the slides. Objectives on the screen and in the panel, F4, Diplomacy, H1 to H6 | as above | 2.5 |
| R13 | Close the score list. Delete the Barracks. 8 messages follow | each message, the chat log at the end | 3 |
| R14 | Delete the Market | the loss text | 0.5 |

### Return of Rome: what is invented or not closed

| Step | Do | Pictures | Minutes |
|---|---|---|---|
| R15 | Start `3. Risky`: the intro, the tabs, the objectives, H1 to H4, F4, then delete the Barracks, 4 messages | the 2 slides, then all as above | 3.5 |

### AoE2 DE

| Step | Do | Pictures | Minutes |
|---|---|---|---|
| A0 | Change to Age of Empires II, Single Player, Campaigns, Custom Campaigns | the screen, each mission name | 2 |
| A1 | Start `1. Clean`: the 10 slides, hints and instructions, the other tabs | as in R2 and R3 | 4 |
| A2 | Objectives, F4, Diplomacy, H1 to H6, then the Barracks and 8 messages | as in R12 and R13 | 4 |
| A3 | Delete the Market. Start `1. Clean` again, skip the slides, delete the Stable | loss text, victory text, the 3 slides after it | 2 |
| A4 | Start `2. Colour first`: 2 slides, tabs, objectives, names, the Barracks, 4 messages, then the Market | as above, and the loss text | 4 |
| A5 | Start `2. Colour first` again, delete the Stable | victory text, the slide after it | 1 |

The steps add up to about 27 minutes for Return of Rome and 17 for AoE2 DE. The part with slides, hints and instructions of Return of Rome takes about 15. If a mission does not load, or a campaign is not listed, that is written under Deviations with what the screen said.

## Results, to fill

Write `yes` (shown as meant), `letters` (the tag or mark stands there), `no` (something else, say what) or `-` (not there).

### Return of Rome

| Place | Colour start | Colour middle | b | i | Line feed | `\n` | Lists | Variable | ō é | Other scripts | Longest whole |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Instructions | | | | | | | | | | | |
| Hints | | | | | | | | | | | |
| Scouts | | | | | | | | | | | |
| History | | | | | | | | | | | |
| Victory | | | | | | | | | | | |
| Loss | | | | | | | | | | | |
| Objective in the panel | | | | | | | | | | | |
| Objective on the screen | | | | | | | | | | | |
| Trigger message | | | | | | | | | | | |
| Chat | | | | | | | | | | | |
| Timer | | | | | | | | | | | |
| Name of a player | | | | | | | | | | | |
| Name of an object | | | | | | | | | | | |
| Campaign title and mission names | | | | | | | | | | | |
| Slide before | | | | | | | | | | | |
| Slide after | | | | | | | | | | | |

### AoE2 DE

| Place | Colour start | Colour middle | b | i | Line feed | `\n` | Lists | Variable | ō é | Other scripts | Longest whole |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Instructions | | | | | | | | | | | |
| Hints | | | | | | | | | | | |
| Scouts | | | | | | | | | | | |
| History | | | | | | | | | | | |
| Victory | | | | | | | | | | | |
| Loss | | | | | | | | | | | |
| Objective in the panel | | | | | | | | | | | |
| Objective on the screen | | | | | | | | | | | |
| Trigger message | | | | | | | | | | | |
| Chat | | | | | | | | | | | |
| Timer | | | | | | | | | | | |
| Name of a player | | | | | | | | | | | |
| Name of an object | | | | | | | | | | | |
| Campaign title and mission names | | | | | | | | | | | |
| Slide before | | | | | | | | | | | |
| Slide after | | | | | | | | | | | |

### Once

| Question | Answer |
|---|---|
| Which tabs does the Objectives window have in Return of Rome? | |
| Up to which letter count is each story seen in our box? | |
| Moved on by hand, does the sound go on over the slides? | |
| Moved on by `Duration`, does the sound go on over the slides, and do the slides go on by themselves? | |
| Which markdown, HTML and icon lines did anything? | |
| Does one bad tag spoil what stands behind it? | |
| Does `Font` colour a slide? | |

## Deviations
