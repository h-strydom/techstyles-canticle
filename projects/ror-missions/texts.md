# How our missions write their texts

**Provisional.** This follows what the campaigns of the game write ([F-0042](../../research/findings/F-0042-the-makers-format-text-only-in-some-places.md)). Nobody has seen yet what the game shows. [EXP-20261226-01](../../research/experiments/EXP-20261226-01-formatted-text-in-the-game/plan.md) looks, and then this changes.

1. Plain text. No `<b>`, `<i>`, markdown or HTML.
2. A colour tag stands only at the start of a trigger message, a chat line or a timer. No colour in panels, objectives, names or slides.
3. A new line is a line feed, never the two letters `\n`. A trigger message, a chat line, a short objective and a slide before a mission are one line.
4. A list uses `- `, or numbers such as `1. ` in the hints. An objective starts with `+ ` when it is needed to win, and with `- ` when it is not.
5. No text is longer than the longest of its kind that the makers wrote. A slide has at most about 450 letters. A longer text becomes several slides.
6. Letters with accents, curly quotes and dashes are fine. Macrons, other scripts and symbols wait for the test.

**Not kept yet.** Our intros put the whole text of the original on one slide, up to 3680 letters with line breaks. Rule 5 is for after the test. The longest intro that [fitted in a rehearsal](tries.md#what-the-rehearsal-showed), of Reign of the Hittites, had 814 letters. Nobody has seen a longer one.
