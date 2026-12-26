# F-0043: Return of Rome takes a colour from a tag only at the start of a trigger message, a chat line or a timer, and shows every other colour and style tag as letters

- Status: proposed
- Confidence: low
- Game: return-of-rome 101.103.57257

## Evidence

[One planned run](../experiments/EXP-20261226-01-formatted-text-in-the-game/results.md), pictures R2, R3, R6, R9, R10, R13. A message and chat line that start with `<RED>` or `<BLUE>` are red or blue as a whole, without the tag. Timers that start with `<RED>` or `<AQUA>` take that colour. `<YELLOW>` and `<GREY>` at the start of a message gave green. A tag in the middle, `<b>` and `<i>` stood as letters in all places read: slides, the three tabs of Objectives, objectives, messages, timers, names and the campaign screen.

## Limits

English, one run. Green, purple and orange were not tried at the start of a message. Markdown, HTML, icon tags and tags that are not closed were not tried. The victory text was not seen. The colour at the start of a slide after a mission was not read.

## Rechecks
