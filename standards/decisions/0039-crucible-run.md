# 0039: A Crucible run is five rolls of the Grand Melee

Status: proposed
Date: 2026-12-29

## Context

A run needs battles that are seen beforehand, rise and can be written to the game, with picks between them. A second way to roll, weigh, pay, save and give would have to be kept like the first. The owner decided on five battles, a pick of 1 of 3 after a win, rules that take a possibility and never strength, and no clock.

## Decision

- A run is a value in the save, beside the Grand Melee. Its battles are rolls of the Grand Melee from one seed, chosen so that each weighs more than the one before.
- A rule that takes a possibility is a Global with a `plan` in the pool. It is proven, offered and given like every Global, and the Grand Melee never rolls it. A Boon or Global that forbids something without a plan is refused.
- A rule may change the map in place of a command of the script: `no_woods` draws it without a tree. It is proven like every effect.
- The boss is an enemy with one Curse and one goal, named in the data of a run.
- One lost battle ends the run. A run is used up when it has ended.
- A won battle of a run pays part of the Grand Melee's pay for the battle as shown. Its wins open no run, no Potential and no swap.
- The stored battle stays as shown. What is no longer offered is left out when it is played, and a lapsed civilization gets a stand-in that follows from the seed. A run that cannot be played at all is ended without being used up.
- One battle is out at a time, of a run or of the Grand Melee, as both share the scenario and its report.
- Your civilization is taken as it stands when the run starts. Picks change only the run.

## Consequences

What makes a battle of the Grand Melee right does so for a run. The save holds a whole run, and changes of a battle's form reach it. A run is only as varied as what matches have shown.
