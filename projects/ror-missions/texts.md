# How our missions write their texts

[EXP-20261226-01](../../research/experiments/EXP-20261226-01-formatted-text-in-the-game/results.md) looked at Return of Rome in one run. The run was undecided, and its findings have low confidence. **Seen** is what that run showed. **We propose** is our choice for our missions, and nothing has proved it. [F-0042](../../research/findings/F-0042-the-makers-format-text-only-in-some-places.md) says what the campaigns of the game write.

## Seen

- A colour tag at the start of a trigger message, a chat line or a timer colours all of it ([F-0043](../../research/findings/F-0043-return-of-rome-colours-only-from-the-start.md)). `<RED>` worked in all three, `<BLUE>` in messages and chat, `<AQUA>` on a timer. In messages `<YELLOW>` and `<GREY>` came out green.
- Colour tags in the middle of a text, `<b>` and `<i>` showed as letters. Markdown, HTML and icon tags were not tried.
- A line feed broke the line on slides, in panels, objectives, messages and chat. In a timer the rest was drawn over the next timer. A mission name ended at it. A name of a player broke on the statistics page and showed only its first line in Diplomacy. A name of an object stayed on one line. The two letters `\n` showed as letters wherever they were read.
- `+ ` and `- ` at the start of an objective showed as a mark.
- A variable by name, `<Name>`, was replaced in objectives, trigger messages and chat. It showed as letters on slides, in the hints and scouts, in names and on a timer.
- A slide neither cuts nor scrolls a long text. At 1920 by 1080 about 1100 letters stood above the buttons ([F-0044](../../research/findings/F-0044-a-slide-does-not-cut-a-long-text.md)). A story of 450 letters was seen whole. The letters appear about 30 in a second.
- The hints and scouts scroll. There is no tab for instructions or history. The victory text of a scenario did not show in the campaign.
- Accents, macrons, curly quotes, dashes, Cyrillic and Japanese showed. A Greek letter with a breathing showed as `?`, and a tab as an empty box.

## We propose

1. Plain text. No `<b>`, `<i>`, markdown or HTML.
2. A colour tag only at the start of a trigger message, a chat line or a timer: `<RED>`, `<BLUE>` or `<AQUA>`. Not `<YELLOW>` or `<GREY>`.
3. A new line is a line feed, never `\n`. No line feed in a timer, a mission name or the name of a player or object.
4. A list uses `- `, or numbers such as `1. `. Each goal is an objective of its own, which starts with `+ ` when it is needed to win, and with `- ` when it is not, such as a goal not to lose something.
5. A variable only in objectives, trigger messages and chat.
6. A slide has at most 800 letters, blank lines counted, and about 450 is better. A longer text becomes several slides.
7. A long text goes into the hints or scouts.
8. No polytonic Greek and no tab signs.

**Directions and numbers.** The top corner of the map is north and the right one is east, as the player sees it ([compass.py](src/ror_missions/compass.py), seen in version 775). Every direction in a text of ours is checked against the map by [test_compass.py](tests/test_compass.py). Where the original numbers its hints, ours go on with its numbers.

**Kept.** [pages.py](src/ror_missions/pages.py) splits each intro. A slide ends at a paragraph, and between two sentences where a paragraph does not fit. 23 intros of the original are longer than one slide.

**The times of the slides.** One voice runs over the slides, and the game turns a slide after its `Duration`. The voice reads the story only, not the place, the goals or the help on how to play ([narrated.json](src/ror_missions/narrated.json)). A slide turns by itself only while the next slide holds more of the story. That is so in 9 intros. All other slides wait for the player. A slide turns no earlier than the voice's share of its words ends. It also stays at least as long as its letters take to appear, at 30 in a second, and then to be read, at 20 in a second. The 30 was seen, the 20 is our proposal. So the next slide may come after the voice has begun its text. Nothing of this has run in the game.

**Objectives.** Each goal is an objective of its own ([objectives.json](src/ror_missions/objectives.json)). The makers of the game do the same: of 1,629 objectives in the campaign files of AoE2 DE that could be read, 696 start with `+ `, 514 with `- `, 391 are headers and 1,205 stand on the screen (`uv run ror-missions counts GAME`, 2026-12-27). So each goal starts with a mark. A second way to win in place of the first has none. A goal not to lose something starts with `- ` and is never ticked: it holds until the mission is won, and then the game has ended. An objective of ours says who must survive, and never counts a loss: `- Xu Fu must survive`. One person or a few who all must live have no counter. Where some may die, those who live are counted: `- <Alive>/4 first villagers alive: at least one must survive`. The owner: "0/1 Xu FU lost should be 'Xu Fu must Survive'". Points of the original that are no goals stand at the top of the hints.

**Ticks and counters.** A goal is ticked by what it asks for. When it can be undone, such as a treasure that is taken back, a watcher switches its objective on again. What is counted has a variable in its objective, and its number stands first: `+ <Discoveries>/5 Discoveries found`. The owner on 2026-12-27: "We should make it [ ] X/7 villagers trained. […] having the number first makes checking progress easier". The sentence of the original stands below it in the full list. Whether the game ticks, takes a tick back and counts as we expect is the question of [EXP-20261227-01](../../research/experiments/EXP-20261227-01-forms-of-objectives/plan.md). Nothing of this has run in the game.

**Left as in the original.** The intros of 60 missions list with `• `, against rule 4. The words and signs are the original's, but for the look of a Discovery ([substitutes.md](substitutes.md#where-one-can-go)), and for plain slips of the original in goals and help, such as Upper for Lower Egypt. Otherwise the story stays word for word, because the voice reads it: what is wrong there is said by our own texts ([our_words.json](src/ror_missions/our_words.json)).

**Open for the game.** Each slide of a mission has its own copy of one picture of 3.2 MB, because the game puts the number of the slide into the name. Whether it takes a name without a number, so that the slides share one file, is not known.
