# 0046: How a civilization gets and loses a unit with an Elite form, and how a match judges it

Status: accepted
Date: 2026-12-31

## Context

This supersedes [0045](0045-crucible-a-borrowed-castle-unit.md), whose matches compared the change of a unit with that of a control. A civilization that multiplies hit points or adds range in the Imperial Age would have made a working unit look wrong.

A mixed civilization can have the Castle unit of another one. The owner has decided that such a unit behaves as in the game: it is trained at the Castle from the Castle Age, and its Elite form is researched there in the Imperial Age for the usual price. The research belongs to one civilization in the data of the game, and whether a script can open it for another one is not known. The fallback that the owner accepts is that the unit becomes Elite by itself in the Imperial Age, at no price.

## Decision

- Both ways are built, and `WAY` in `give/elite.py` chooses one. The research is the first choice.
- The research is opened with `cModifyTech` and `cAttrSetState`, and only in the Imperial Age, as a technology that is switched on skips what it requires ([F-0007](../../research/findings/F-0007-enabling-a-technology-skips-requirements.md)).
- By itself means that the script does what the research does in the data of the game, mostly the upgrade of the unit. It does not switch on the Elite unit beside the old one, which could give two buttons.
- A civilization that loses the unit loses the research, and every technology that switches the unit on. That takes Anarchy from the Goths and Marauders from the Huns, which would bring the unit back in another building; Your Civs says so on their cards. This adds to [0033](0033-crucible-taking-a-piece-away-and-what-stays-open.md), which stays.
- Such a unit is proven by a castle match of the bench, in which the script orders training and research. The unit that stands has to be what the same player's own Elite unit is, and a control of the unit's own civilization shows that this can be read. A proof names the way, so one of the other way does not count.

## Consequences

None of this was seen in the game. A proof does not show the price, neither of training nor of the research. Each unit needs its place in a match, two units in one. A unit that comes from the Dock cannot be tried, as the bench has no water.
