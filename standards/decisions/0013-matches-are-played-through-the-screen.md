# 0013: Matches are played through the screen, and the runner is a package of its own

Status: accepted
Date: 2026-12-25

## Context

Research needs many matches between two computer players, without a person. The plan was AoE2Control, but it does not run on the server ([decision 0003](0003-brain-apart-from-the-game.md) calls it the first connection, and replaceable). An [experiment](../../research/experiments/EXP-20261225-02-state-and-winner-by-script/plan.md) showed that a script in a random map can write the state of both sides and the winner to a file.

The game has no command to start a match. Something has to use its menus. A program inside the game, reading its memory or changing its files is ruled out.

## Decision

- `tools/matches/` is a new package with one command. It clicks through the menus, installs our map and script, and reads the files that the game writes.
- It recognises a screen by comparing small parts with references. The references are art of the games. [BOR-5](../borrowed.md#bor-5) allows only pictures that a project shows in git, so they stay outside, and the command `matches learn` makes them.
- One file, `desktop.py`, reaches the game. Its commands, paths and names are in a local file, because this repository is public.
- [Pillow](https://python-pillow.org/) reads and compares the pictures. It is the usual library for this, has the licence MIT-CMU, and needs nothing else. OpenCV and programs that read text from pictures were the other options. They are much larger, and the screens never vary.
- We read the recording ourselves, in about 60 lines. The library mgz reads much more, also the header with the text of the computer players ([OPP-2](../opponents.md#opp-2)). Our reader jumps over it.
- The line of a match gets new optional fields: how it ended, what each source says, the batch, two times, and notes.

## Consequences

- The runner supports one size of the window. An update that moves a button stops it with a picture, and then `screens.json` or a reference changes.
- The references are not shared. Somebody else makes them once.
- This is not the connection for the brain of our AI. That needs its own record.
