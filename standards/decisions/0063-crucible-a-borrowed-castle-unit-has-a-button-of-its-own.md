# 0063: A borrowed Castle unit has a button of its own

Status: accepted
Date: 2026-12-31

## Context

This adds to [0046](0046-crucible-a-castle-unit-judged-by-the-players-own-elite.md). In the first battle in the game a borrowed unit did not come. A match that tried several ways showed why. A unit on a button where another one stands, the dark one of the own unit too, is not shown and cannot be trained. The upgrade to an Elite form brings the button of the Elite form with it. Some units have a second place to be trained, and a change of the button that names no place may reach that one. A research of another civilization stays "not ready" when it is switched on, and can be started when it is forced.

## Decision

- A borrowed unit and every form of it stand on button 9 of the Castle, set for the Castle place by its number. No unit and no research of the game stands there.
- A button that hides another is a fault, and no unit is offered without a button that is known to be free. So only a unit that a Castle trains can be brought.
- The research of the Elite form is opened with `cAttrSetState` 2, in the Imperial Age.
- Nothing needs a data mod. A unit that a script cannot bring is not offered.

## Consequences

The own unit's button stays, dark, on button 1. One borrowed unit fits, which is all that a player has. If the game gets a unit or a research on button 9, it has to move, and nothing but a match shows that.
