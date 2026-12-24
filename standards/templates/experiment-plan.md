---
id: EXP-20261224-01
title: One line
kind: confirmatory # confirmatory | exploratory
status: planned # planned | running | done | abandoned
question: One sentence
prior_search:
  words: ["army stops at wall"]
  related: [] # findings, such as F-0012
  why_not_answered: One sentence
expectation: What you expect, with a direction, so that it can be wrong
main_measure: win rate # exactly one
baseline: commit of the version to compare with
candidate: commit of the new version
game: aoe2-de # aoe2-de | return-of-rome
build: "0" # game build number
maps: name of a fixed list
opponents: name of a fixed list
unit: pair of games on the same map, sides swapped
method: fixed_n # fixed_n | sequential
max_games: 0
pass: The exact rule
fail: The exact rule
undecided: What happens when max_games is reached
void: Which matches do not count, such as a game crash
attempt: 1 # which try at this idea
plan_review:
  by: Who attacked the plan
  changed: What changed because of it
---

## Why

## What would change my mind

## Deviations

Add only: date, change, reason, and whether results were already seen.
