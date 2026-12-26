# F-0042: In the campaign files of the game that could be read, the makers write colour tags in the texts of some trigger effects and no formatting tag on slides, in the panels or in objectives

- Status: proposed
- Confidence: low
- Game: aoe2-de 101.103.57257

## Evidence

Counted on 2026-12-26 from the installed game, English, for [EXP-20261226-01](../experiments/EXP-20261226-01-formatted-text-in-the-game/plan.md). This says what the makers write, not what the game shows. `uv run ror-missions counts GAME` makes the numbers again, except the colour of `Font`, which was read once by hand. Sources:

- AoE2 DE: the 227 scenarios that AoE2ScenarioParser 0.9.9 reads from the open campaign files (8 more could not be read), and the slide files (`<campaign>.json`, 2 could not be read). Texts were looked up by their string number. Each different text counts once.
- Return of Rome: its campaign files are locked, so there are only the slide files and the strings file of the mode. There, the kind of a text is guessed from its form, for the missions of Sargon, Pyrrhus and Trajan.

The longest length counts the letters with the tags.

### AoE2 DE

| Place | Texts | Longest, letters / lines | What is in them |
|---|---|---|---|
| Instructions | 20 | 633 / 11 | line breaks 14, lines that start with `- ` 7 |
| Hints | 223 | 1482 / 17 | line breaks and numbered lines in all 223 |
| Scouts | 224 | 1819 / 20 | line breaks and `- ` lines in all 224 |
| History | 4 | 102 / 8 | line breaks 3 |
| Victory | 1 | 1124 / 5 | line breaks |
| Loss | 0 | | |
| Objective, in the panel | 1037 | 499 / 10 | `+ ` 577, `- ` 444, variables in 25, line breaks in 11 |
| Objective, short, on the screen | 1011 | 127 / 3 | `+ ` 572, `- ` 426, variables in 209, line breaks in 1 |
| Message of a trigger (Display Instructions) | 3289 | 322 / 1 | colour tags in most, 8 colours; no line break |
| Chat of a trigger | 61 | 147 / 1 | colour tags, 6 colours |
| Timer of a trigger | 71 | 66 / 1 | `%d` in all, colour tags |
| Name of an object, by a trigger | 217 | 29 / 1 | no tag |
| Name of a player, by a trigger | 9 | 20 / 1 | no tag |
| Description of an object or technology, by a trigger | 3 | 225 / 4 | `<b>`, `<i>`, `<cost>`, `<hp>` and others of the unit pages |
| Slide before a mission | 1570 | 453 / 1 | no tag and no line break |
| Slide after a mission | 1156 | 430 / 4 | no tag; line breaks in 1 |

### Return of Rome

| Place | Texts | Longest, letters / lines | What is in them |
|---|---|---|---|
| Hints | 15 | 1049 / 13 | line breaks, numbered lines |
| Scouts | 15 | 1349 / 17 | line breaks, `- ` lines |
| Objective, both forms together | 121 | 261 / 5 | `+ ` and `- `, variables in 25 |
| Message with a speaker | 326 | 315 / 1 | colour tags, 8 colours |
| Slide before a mission | 189 | 446 / 1 | no tag and no line break |
| Slide after a mission | 78 | 321 / 1 | no tag and no line break |

`<b>`, `<i>`, `<cost>` and `<hp>` stand 67 to 167 times in the strings file of the mode, and in none of the mission texts above.

### Letters and symbols

Curly quotes, dashes, `…` and letters with accents such as é and è stand on slides, in messages and in panels. No mission text of these has a macron (ō), a private glyph or an emoji. Lists are written with `+ `, `- ` or `1. `. The dot `•` stands 17 times in the strings file of Return of Rome.

### Fields of the slide files

Every slide has `Duration`, `TextFadeDuration`, `String` and `TextRect`. Some have `ImageRect`, `FadeInTime` and `FadeOutTime`. 16 slides of AoE2 DE have `Font`, with `TextColor` and `TextOutlineColor`, both white. No slide file sets a size of the letters or an alignment. A sequence of slides of AoE2 DE, before or after a mission, has 1 to 16 slides, mostly 2 to 6. One of Return of Rome has 2 to 10.

Our own campaigns write one slide with the whole text of the original. The longest intro among the 61 missions has 3680 letters with line breaks, 8 times the longest slide of the makers.

## Limits

English. The claim is about the files that could be read: 8 scenarios and 2 slide files could not, and the locked campaigns are missing, among them all of Return of Rome. Texts of triggers that name a string number that is in no strings file count with the text in the scenario. What the game does with any of this was not looked at: [EXP-20261226-01](../experiments/EXP-20261226-01-formatted-text-in-the-game/plan.md).

## Rechecks
