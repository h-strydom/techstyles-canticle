# How our missions write their texts

These rules follow one run of [EXP-20261226-01](../../research/experiments/EXP-20261226-01-formatted-text-in-the-game/results.md) in Return of Rome, and what the campaigns of the game write ([F-0042](../../research/findings/F-0042-the-makers-format-text-only-in-some-places.md)).

1. Plain text. No `<b>`, `<i>`, markdown or HTML.
2. A colour tag stands only at the start of a trigger message, a chat line or a timer, and it colours all of it ([F-0043](../../research/findings/F-0043-return-of-rome-colours-only-from-the-start.md)). Use `<RED>`, `<BLUE>` or `<AQUA>`. Not `<YELLOW>` or `<GREY>`.
3. A new line is a line feed, never the two letters `\n`. No line feed in a timer, a mission name or the name of a player or object.
4. A list uses `- `, or numbers such as `1. `. An objective starts with `+ ` when it is needed to win, and with `- ` when it is not; the game shows a mark there.
5. A variable by name, `<Name>`, stands only in objectives and trigger messages. Elsewhere it shows as letters.
6. A slide has at most 800 letters, blank lines counted. A longer text becomes several slides: nothing scrolls, and from about 1100 letters the text runs over the buttons ([F-0044](../../research/findings/F-0044-a-slide-does-not-cut-a-long-text.md)). Prefer about 450, because the letters appear about 30 in a second.
7. A long text belongs in the hints or scouts, which scroll. There is no tab for instructions or history, and the victory text of a scenario is not shown.
8. Accents, macrons, curly quotes, dashes, Cyrillic and Japanese are fine. Polytonic Greek may show as `?`. No tab signs.

**Not kept yet.** Our intros put the whole text of the original on one slide, up to 3680 letters with line breaks. Rule 6 asks to split them.
