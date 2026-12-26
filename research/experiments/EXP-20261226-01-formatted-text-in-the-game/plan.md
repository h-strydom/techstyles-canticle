# EXP-20261226-01: Which formatting does the game show in each place where a mission has a text?

- Searched: text, format, colour, tag, bold, slide, intro, objective, hint, instruction, line break, length
- Found: [F-0004](../../findings/F-0004-instructions-do-not-show-in-a-campaign.md) says that the instructions do not show before a campaign mission, and nothing about their form. [F-0042](../../findings/F-0042-the-makers-format-text-only-in-some-places.md) says what the makers write, not what the game shows. Fact 14 of the [old findings](../../old-findings.md) is about the fade and the place of intro text.
- Attempt: 1
- Main measure: how many cells of the two tables below are filled from a picture of the game
- Pass: all cells of the columns colour and line break are filled for Return of Rome, and both controls hold: a colour tag at the start of a trigger message colours it, and a line feed breaks a line in the hints
- Fail: a control does not hold. Then the test or our way to write the files is wrong, and no cell counts before that is found
- Undecided: anything else
- Stop: after one run of each mission of the campaign and one of the scenario, and at most 20 minutes with the game on
- Review: not yet

## Method

One person or one runner, on the current build, in English. Game speed Normal (1.7). No cheats.

**Files.** `uv run ror-missions wording GAME FOLDER` makes them, with GAME the folder of the installed AoE2 DE and FOLDER outside every repository. The texts stand in [forms.py](../../../projects/ror-missions/src/ror_missions/wording/forms.py). The commit goes into the results.

- `Canticle Text Test`, a mod with a campaign of two missions for Return of Rome. Mission 1 has all forms in every place. In mission 2 every panel starts with a colour tag and ends with one line of 4500 letters.
- `canticle-text-test-aoe2.aoe2scenario`: mission 1 again, for AoE2 DE.

Each line of a text starts with a label such as `C2 red:`, which holds no tag. So a picture shows by itself what worked: the word looks different and its tag is gone, or the tag stands there as letters. A ruler says after each 50 letters how long it is up to there, and tall texts number their lines, so a cut shows where it is.

| Group | What it tries |
|---|---|
| P | plain text |
| C | 8 colour tags in the middle of a line, `<DEFAULT>`, small letters, other colour names |
| S | `<b>`, `<i>`, `<u>`, colour with bold, a tag that is not closed |
| N | line feed, the two letters `\n`, return, `<br>`, empty line, spaces, tab |
| L | `•`, `- `, `+ `, `* `, numbers, indent |
| M | markdown |
| H | HTML, a hex colour, entities, an unknown tag |
| I | `<cost>` and other tags of unit pages, guessed icon tags, symbols, private glyphs |
| V | a variable by name and by number, the form of a player's stock, `%d` and braces |
| E | Ōkuni, macrons, é, other scripts, quotes, dashes |
| R, T | ruler and tall text |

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

The colour in the middle of a text is the least sure. The strings files of the game hold 565 lines with a tag that is not at the start, against 6410 that start with one. The [UGC guide](https://ugc.aoe2.rocks/scenarios/triggers/effects/effects/) says for Display Instructions, Send Chat and Display Timer that the message must begin with the colour tag.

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
| A slide with `Duration` 5 | goes on by itself |

Others say: colour tags do not work in objectives ([forum, 2021](https://forums.ageofempires.com/t/ingame-objectives-cannot-be-colored/138068)), against a [Steam post of 2020](https://steamcommunity.com/app/813780/discussions/0/1743392703800650386/) that puts them there. The [UGC guide](https://ugc.aoe2.rocks/scenarios/triggers/effects/effects/) says that the description of an object replaces `<cost>`, `<hp>` and others, and that a timer replaces `%d`. We found no public source about slides.

## Steps and pictures

About 19 minutes. Take each picture of the whole screen. Name it by the step, such as `04-hints-top.png`.

Before: copy the folder `Canticle Text Test` into `mods/local` of the user folder, switch it on under Mods, and start the game again. Copy the AoE2 scenario into `resources/_common/scenario` of the user folder.

| Step | Do | Pictures | Minutes |
|---|---|---|---|
| 1 | Return of Rome, Single Player, Campaigns, Custom Campaigns, Canticle Text Test | the screen; each mission name with the mouse on it | 1 |
| 2 | Start `1. All forms`. Go through the intro. Wait at the slide before the last: the last one goes on after 5 seconds | each of the 15 slides | 3 |
| 3 | In the map, at once: the objectives on the screen | one | 0.5 |
| 4 | Open Objectives. Each tab that is there: top, then scroll to the end | each tab: top, every further page, end | 4 |
| 5 | Open the score list (F4) and Diplomacy | both | 0.5 |
| 6 | Click the 5 houses of the lower row, one after another | each with its panel | 1 |
| 7 | Select the house START, press Delete. 16 messages follow, one each 15 seconds of the game. Take each while its number shows at the end | 16, and the chat log at the end | 2.5 |
| 8 | Select the house WIN, press Delete | victory text, both slides after it | 1 |
| 9 | Start `2. Colour first`: intro, each tab top and end, then delete the house LOSE | 3 slides, the tabs, the loss text | 2.5 |
| 10 | AoE2 DE, Single Player, Custom Scenario. Steps 3 to 7 again, the tabs only top and end. Then delete WIN | as above | 3 |

If a mission does not load, or the campaign is not listed, that is written under Deviations with what the screen said.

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
| Objective in the panel | | | | | | | | | | | |
| Objective on the screen | | | | | | | | | | | |
| Trigger message | | | | | | | | | | | |
| Chat | | | | | | | | | | | |
| Timer | | | | | | | | | | | |
| Name of a player | | | | | | | | | | | |
| Name of an object | | | | | | | | | | | |

### Once

| Question | Answer |
|---|---|
| Which tabs does the Objectives window have in Return of Rome? | |
| Which markdown, HTML and icon lines did anything? | |
| Does `Font` colour a slide? | |
| Does the slide of 5 seconds go on by itself? | |

## Deviations
