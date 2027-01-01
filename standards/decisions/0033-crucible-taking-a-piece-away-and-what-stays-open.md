# 0033: How a civilization loses a piece, and what the bench cannot settle

Status: superseded by 0066
Date: 2026-12-29

## Context

This supersedes [0032](0032-crucible-taking-a-piece-away.md), which said that the first match settles every guess. No match researches an Elite form after its unit was switched off.

A mixed civilization puts a piece of another one in the place of its own. The game gives a civilization its own pieces before any script runs, so the script has to take them away. The documentation of XS names commands for switching a unit and a technology off and for reading both back ([constants](https://ugc.aoe2.rocks/general/xs/constants/constants/), [functions](https://ugc.aoe2.rocks/general/xs/functions/functions/)). It names none that undoes a bonus. None of this was seen in the game.

## Decision

- A unique unit is switched off with `cEnableObject` and `cAttributeDisable`. That this holds when a later age or a building would open it again is a guess.
- The button of a unique technology is switched off with `cDisableTech`.
- A bonus is researched already, so each number is changed the opposite way: multiplied by one over its factor, or with its sum subtracted. That prices come back without a rounding error is a guess. A bonus with anything else, or one that makes a thing free, cannot be taken away, and its slot stays.
- Taking away is written as effects, so that `give`, the digests, the test bench and the proofs treat it as one more version of a piece, `removed`.
- A slot opens only with a proof of the taking away, as a piece is offered only with a proof.
- A proposed piece is not taken away, as it is not offered: its card would say what nobody has looked at.
- A team bonus stays with its civilization. What another piece does for the whole team is not given at all, until the allies get it.

## Consequences

The first matches of the bench with removals settle the guesses, except one that stays open: whether researching the Elite form of a unit that was switched off brings it back. A removal is read in a match of the civilization that has the piece, so reading all of them takes about one match for each civilization. An effect that the data of the game has and ours does not say is not taken away. About half of the confirmed bonuses can be taken away; more needs the prices from the technology tree, or a data mod.
