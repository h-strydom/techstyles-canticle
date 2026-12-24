# 0008: The owner's copy is on the PC

Status: accepted
Date: 2026-12-24

## Context

[Decision 0002](0002-agents-commit-owner-pushes.md) put the owner's copy on the NAS and named the way back: move it to the PC if a network drive does not work.

It was tried on Windows on 2026-12-24. Files and git worked. The installed tools did not: Node could not start a program from the drive, and Windows refused to load a library from it. On the PC's own disk all checks passed.

The other option was to keep the files on the NAS and only the tools on the PC. That needs a setting in every terminal, in the commit hooks and in VS Code, and each new tool can break it again.

## Decision

The owner's copy is on the PC's own disk. The exchange repository stays on the NAS. The rest of decision 0002 does not change.

## Consequences

- Nothing has to be set for a tool to work.
- Agents cannot read the owner's copy. They see the owner's commits after the push to GitHub.
- Work that the owner has not pushed is only on the PC.
