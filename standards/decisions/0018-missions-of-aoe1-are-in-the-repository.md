# 0018: What the missions need of AoE1 DE is in the repository

Status: accepted
Date: 2026-12-25

## Context

The missions for Return of Rome are built from an installed AoE1 DE ([decision 0014](0014-ror-missions-is-one-package.md)). Whoever has no AoE1 DE could build none, and no check could look at the real missions. The owner asked whether the files can come along.

Microsoft's [Game Content Usage Rules](https://www.xbox.com/en-US/developers/rules), read on 2026-12-25, do not clearly allow it:

- They encourage fans to make and share free items with game content, under a notice, and the permission can be withdrawn. They do not mention loose files.
- **Unpacking:** "You can't reverse engineer our games to access the assets or otherwise do things that the games don't normally permit in order to create your Items." Our reader unpacks the campaign and picture files of the game.
- **Passing on:** the licence is "personal, non-exclusive, non-sublicenseable, non-transferable, revocable" and for "personal, noncommercial" use. Whoever takes a copy from here gets no licence from us.
- **Third parties:** music and sounds often belong to others. The voices are read texts without music, and who holds the rights to them is not known.

## Decision

The owner read these rules and chose to keep the files here. His reasons: the project is free and earns nothing. It makes no other game out of the files, but stays inside Microsoft's own, and nobody can use the missions without a legal copy of that. In the worst case we change something or take it down.

This record does not claim that the rules allow it.

- One folder, `borrowed/aoe1-de/`, in the form of [BOR-7](../borrowed.md#bor-7): missions, texts, voices for intro and victory, and the pictures of the campaigns. The texts are what to do, hints, victory, defeat and history of each mission, and the scenarios carry all five. Not under the GPL, and with Microsoft's notice.
- **No AI.** A scenario file of the original carries the game's AI. So the missions are kept as text in our own form, and a check looks at the names and the content of all files.
- What Return of Rome cannot play stays out, such as the voices for a defeat. So does what nobody needs yet.
- It is committed once, because git keeps every version of a sound for good. The limit is 150 MB.
- The command that makes the folder needs two packages, [lz4](https://pypi.org/project/lz4/) (BSD) to unpack the game's pictures and [Pillow](https://pypi.org/project/pillow/) (MIT-CMU) to write them. The project had no outside dependency for pictures before.

**The way back:** if Microsoft or a holder of rights objects, the folder is removed. Taking it out of the published history needs a rewrite and a forced push. This record allows that as a second exception to [COM-5](../commits.md#com-5), beside the one of [decision 0007](0007-game-art-is-in-the-repository.md). Only the owner does it ([COM-6](../commits.md#com-6)).

## Consequences

- `ror-missions convert FOLDER` builds every mission without AoE1 DE.
- A copy of the repository gets much larger.
- A finished scenario still holds a map of Microsoft, and still may not lie in the repository.
- Somebody may object, and then the missions need an installed AoE1 DE again. The commands can still read one.
