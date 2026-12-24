# 0010: A build is the version of the game program

Status: accepted
Date: 2026-12-25

## Context

[Decision 0009](0009-research-records.md) wrote the current build as Steam numbers it. The records of the older projects use the version of the program. With two kinds of numbers, `uv run check --recheck` lists findings as old that were tested on the current game.

The installed game showed both on 2026-12-25: version 101.103.57257.0 is Steam build 26272505.

## Decision

Findings, matches and the line `Current build` use the version of the program, without the last `.0`. The Steam number stands beside the current build in the text. The rest of decision 0009 does not change.

## Consequences

- Findings from the older projects can be compared with new ones.
- A Steam update that leaves the version of the program as it is does not show.
