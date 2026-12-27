# Files from elsewhere

Other people's AIs follow [OPP-1](opponents.md#opp-1) and never come in.

### BOR-1

Other people's files live only in `borrowed/`, one folder for each origin. The folder holds the licence, and an `ORIGIN.md` with the source, version and date.

- Source: none
- Mark: our own judgement
- Check: in place (`borrowed`). A reviewer looks for other people's files elsewhere.

### BOR-2

Nothing enters `borrowed/` without a licence that allows it in a public repository. Code also needs one that fits the GPL-3.0, such as MIT, BSD or Apache-2.0 ([decision 0012](decisions/0012-canticle-is-gpl.md)). The games' own art enters under Microsoft's rules ([BOR-5](#bor-5)).

- Source: none
- Mark: our own judgement
- Check: in place (`borrowed`) for a missing licence. A reviewer reads what it allows.

### BOR-3

Borrowed files are never edited. Our changes live in our own code. The script that brings the games' art may resize and convert it.

- Source: none
- Mark: our own judgement
- Check: in place (`borrowed`), over all commits. One version of a file never gets other content, also not by way of a new name. A newer version changes `Version` in its `ORIGIN.md`.

### BOR-4

A piece of one of the owner's older repositories enters when a project needs it. It passes the same checks as new code and comes without its old history.

- Source: none
- Mark: our own judgement
- Check: reviewer

### BOR-5

The games' own art lives in `borrowed/game-art/` and nowhere else, so that it can be taken out in one step. What the missions of AoE1 DE need has its own folder ([BOR-7](#bor-7)). The folder holds:

- Microsoft's notice, as its licence file.
- An `ORIGIN.md` with the game as `Source`, the build as `Version`, and the date.
- Only pictures that a project shows, made by a script from an installed game. No sound, game data, scenarios or AI files.

Facts that a program of ours reads out of the games' data and keeps in a form of our own are not covered by this rule. They stand in the project that needs them, such as the technology trees and footprints of `ror-missions`. The owner decided on 2026-12-25 that what that port needs belongs in the repository.

- Source: [Game Content Usage Rules](https://www.xbox.com/en-US/developers/rules). They allow free apps by fans, and the permission can be withdrawn. They do not mention publishing the loose files. That is the owner's choice: [decision 0007](decisions/0007-game-art-is-in-the-repository.md).
- Mark: our own judgement
- Check: in place (`borrowed`) for other files in that folder, and in place (`languages`) for pictures beside our own code. A reviewer looks for game art in the folders of other origins, and whether a project shows each picture.

### BOR-6

An app that shows game art carries Microsoft's notice with a link to those rules. It is free, and it does not use a logo of Microsoft or the games as its own.

- Source: [Game Content Usage Rules](https://www.xbox.com/en-US/developers/rules)
- Mark: common practice
- Check: reviewer, until the first app shows game art

### BOR-7

What we keep of the campaigns of AoE1 DE lives in `borrowed/aoe1-de/` and nowhere else, so that it can be taken out in one step. The command `ror-missions keep` makes all of it from an installed game. The folder holds:

- Microsoft's notice as its licence file, and an `ORIGIN.md`. Nothing here is under the GPL.
- The missions as text in a form of our own: map, objects, players, goals and the numbers of their texts. **Never a scenario file, and never anything of an AI**, because the original files carry the AI in them ([OPP-1](opponents.md#opp-1)).
- The texts of the campaigns, the maps shown before a mission, the pictures of campaigns and victories, the figures of units for campaign pins, and the voices for intro and victory.

- Source: [Game Content Usage Rules](https://www.xbox.com/en-US/developers/rules). They do not clearly allow this: they forbid reverse engineering to get at the assets, and their licence cannot be passed on. The owner chose it knowing that: [decision 0018](decisions/0018-missions-of-aoe1-are-in-the-repository.md).
- Mark: our own judgement
- Check: in place (`borrowed`). It allows only the names of files that the command makes, and looks at how a sound or picture begins. In a mission it allows only the words of our form, no text longer than a name, and no more tiles than the map has. It looks for script rules in all texts. A reviewer listens and looks.
