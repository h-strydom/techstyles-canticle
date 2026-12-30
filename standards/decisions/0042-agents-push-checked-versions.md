# 0042: Agents push checked versions to GitHub

Status: accepted
Date: 2026-12-30

## Context

[Decision 0002](0002-agents-commit-owner-pushes.md) left every push to GitHub to the owner. By now the owner tries a version after `git take`, or as a subscribed mod, and the page of each mod links to GitHub. So GitHub was often hundreds of commits behind what the mods hold, and a mod had to wait for a push. The hook also ran all checks again on the owner's PC, on a version that had passed them.

The owner decided on 2026-12-30 that agents may push.

## Decision

- Agents push `main` to `origin`, after the same commit was accepted by `exchange`. Its hook has run all checks on it.
- Only `main`, never another branch, and never by force. [COM-5](../commits.md#com-5) stays.
- One agent does it: the one that hands the version over.
- The rest of decision 0002 stays: agents work in their own copies, and the owner takes a version with `git take`.
- Making a mod public, or updating a public one, still needs the owner's word each time.

## Consequences

- A push cannot be taken back. What must not be public has to be found before the handover, by the check for private words and by the review.
- The owner's own commits go to GitHub as before. An agent merges `origin/main` before each handover.
