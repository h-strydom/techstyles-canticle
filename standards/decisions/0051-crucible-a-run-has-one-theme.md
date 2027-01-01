# 0051: A Crucible run has one theme

Status: proposed
Date: 2026-12-31

## Context

[Decision 0039](0039-crucible-run.md) rolls five battles of the Grand Melee and adds rules to some. The player locks in a civilization and items at the start, and could then meet three battles that punish archers and two that punish something else. The owner decided that a run has one theme.

## Decision

- A run has one theme, rolled when it opens. A theme names the enemy civilizations that fit it, what holds in all five battles, the curses that each battle adds, the boss, and the answers a player can bring. The themes are data in `run/data/themes.json`.
- A battle of a run is no longer a roll of the Grand Melee. It is built from the theme: its enemies hold together, with no ally, and nothing else is rolled onto it. Maps, seeds and goals still vary.
- Nothing of an earlier battle is gone or weaker in a later one. A rule that takes a possibility away stands in all five battles of a theme or in none. No theme has one today.
- A theme may fix a dial of every map, such as walled starts or few mines. This takes no proof, as it is part of the map.
- A theme is offered when its modifiers, its boss and enough of its civilizations were seen in the game. A run opens when one theme is whole.
- A pick is boons only, each common or wild. No piece is borrowed in a pick any more.
- The Crown upgrades of a run are rules with levels, all 0 today. A run keeps the levels that it was opened with. All In is for one battle, never the run.
- A price of yours falls by 80% at most, over all that Crucible gives.
- A run has a number of lives, 0 without an upgrade. A lost battle ends a run that has none left.
- A run without a theme, from an older save, is dropped. It stays due, and a new one is rolled.

## Consequences

The rest of decision 0039 stays. A theme needs its enemies seen with its curses, so matches decide which themes can be played. A later swap of a map changes one battle's seed, another theme rolls the run again, and a struck curse leaves one battle: the run holds each battle as it is, so each of these changes only the run.
