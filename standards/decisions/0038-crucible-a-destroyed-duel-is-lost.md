# 0038: A duel that ends with you destroyed is lost

Status: accepted
Date: 2026-12-29

## Context

In a real duel the report often still says what you had before your last thing fell, so a plain defeat was not counted. In the recorded duels, "player defeated" held for you only after real destruction ([F-0053](../../research/findings/F-0053-resigning-a-duel-and-quitting-defeat-nobody.md)).

## Decision

This changes two points of [0037](0037-crucible-never-lost-by-leaving.md), and the rest of it holds. A duel that has ended with you defeated and the enemy not is lost, whatever was left and also in a report of version 4; with several enemies or an ally 0037 holds. The game's winner no longer makes a win, as a computer player who gives up is held as defeated.

## Consequences

If a quit or a resignation in a duel ever reads as defeated, it is counted as lost.
