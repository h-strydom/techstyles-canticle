# 0066: The Crown Shop, and a team bonus that can leave

Status: accepted
Date: 2026-12-31

## Context

This supersedes [0033](0033-crucible-taking-a-piece-away-and-what-stays-open.md). The owner approved 27 upgrades that are bought with Crowns. Some change only what the program allows, others what a battle is given. One of them lets a team bonus be swapped, which 0033 ruled out. Nothing may be offered that no match has shown.

## Decision

All of 0033 that is not named here holds.

- A level stands in the save's `upgrades` under the id of the upgrade, beside those of the Glory Store. What a run allows has the id that `run/data/run.json` had for it already.
- `melee/data/crown_shop.json` marks what works outside the battle only. That is sold without a match, and only while there is something for it to work on. All else waits for `seen`, as in the Glory Store.
- A team bonus leaves its civilization like a bonus: with the opposite change, which the allies get too, and a bonus that comes in is theirs too. An ally who plays the player's own civilisation keeps that bonus, as he has it by himself. So its removal needs a proof and a person's word for the ally.
- A civilisation can have one unique unit and one team bonus beside its own (`added` in the save), one bonus that counts twice (`twice`) and one Lost Art (`lost`). These are new fields with defaults, so the version of the save stays ([0060](0060-crucible-a-save-lives-through-later-versions.md)).
- Counting twice gives a second change so that both together are double the first: +25% becomes +50%, -25% becomes -50%, and no factor goes below a fifth. A bonus that grows in steps counts twice as a whole. What is only there or not cannot count twice.
- A Lost Art is opened in the Imperial Age, as a switched on technology skips what it requires. Only technologies that the data names as had by few are offered.
- Kindred Banners draws the ally from the player's civilizations other than the one played, and gives it the player's version.

## Consequences

None of the new commands was seen in the game. A computer ally with a borrowed unit may not train it. Old Soldiers stays unsold, as the game has one difficulty for all computer players.
