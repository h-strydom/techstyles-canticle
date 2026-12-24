# 0007: Art of the games is in the repository

Status: accepted
Date: 2026-12-24

## Context

Crucible shows the games' own icons and art, and the owner wants to keep that. Microsoft's [Game Content Usage Rules](https://www.xbox.com/en-US/developers/rules), read on 2026-12-24, allow free apps by fans to use game content. The app carries a notice, and does not use a logo of Microsoft or the games as its own. The permission can be withdrawn.

The rules do not mention publishing the loose files in a repository. The other option was to copy the art from the player's installed game when the app is set up, and to keep it out of git.

## Decision

The owner chose to keep the pictures in git, because that makes testing and managing easier. They live only in `borrowed/game-art/`, in the form of [BOR-5](../borrowed.md#bor-5).

If Microsoft objects, the folder is removed. Taking it out of the published history as well needs a rewrite and a forced push. This record allows that, and it is the only exception to [COM-5](../commits.md#com-5). Only the owner does it ([COM-6](../commits.md#com-6)).

## Consequences

- A fresh copy works without an installed game.
- The [MIT licence](../../LICENSE) covers our own work only, and the README says so.
- We rely on a reading of rules that do not speak about our case. The one folder keeps the way back short.
- After such a rewrite, everyone takes a new copy.
