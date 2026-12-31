# 0069: An achievement is met once, and a battle gives its buff only once a match has shown it

Status: accepted
Date: 2026-12-31

## Context

The owner approved 24 achievements in four tiers, each with a small buff that stays. Some buffs act in a battle, which may give nothing that no match has shown, and some only in the menus. Several ask about Crucible runs, whose battles were not kept.

## Decision

- An achievement is judged from the battles that the save keeps. Once met it is written into the save and stays.
- The battles of a run are kept in `run_battles`, apart from `battles`, so the feats and History count what they counted.
- One that asks for a number of the game counts only once a match has shown that number. An old battle that did not record it never counts.
- A buff of a battle is given once its `seen` names a match, or the store upgrade that it goes into has one. A buff of the menus is given at once.
- A buff that raises an upgrade is added to that upgrade's total, so the store shows the value that a battle gets.
- A piece swap more is one civilisation bonus swap more, as only the rules of each kind of piece allow or refuse a swap.

## Consequences

The page can show an achievement as done whose buff no battle gives yet, and says so. The Relic in the Monastery hangs on a trigger that no match has tried.
