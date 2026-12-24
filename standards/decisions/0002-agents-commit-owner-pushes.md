# 0002: Agents commit, only the owner pushes

Status: accepted
Date: 2026-12-24

## Context

Agents write most of the code, sometimes several at once. The owner wants to open, run and edit the repository on Windows without files changing underneath. [Git advises against](https://git-scm.com/docs/gitfaq) sharing one working folder between two systems. GitHub is public, so a push cannot be taken back.

## Decision

- The owner's copy is on the NAS. It receives only finished, checked work, in one step that the owner starts.
- Agents work in their own copies on a server. They hand over through a small exchange repository and never write in the owner's copy.
- Agents commit. Only the owner pushes to GitHub.
- A separate playtest folder holds the newest unreviewed build, clearly marked. Nothing goes from there into the finished copy except through the checks.

## Consequences

- The owner's open edits are safe. If they touch the same file as new work, taking that work stops and changes nothing.
- GitHub can be behind the owner's copy.
- Use on a Windows network drive is not tested yet. If it is too slow or does not work, the owner's copy moves to the PC and the exchange stays on the NAS.
- Rule: [COM-6](../commits.md#com-6).
