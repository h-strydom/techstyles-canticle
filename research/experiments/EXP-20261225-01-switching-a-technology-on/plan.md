# EXP-20261225-01: In AoE2 DE, can a player research a technology that a trigger switched off and on again, although its age is missing, when the editor made the scenario?

- Searched: technology, enable, disable, requirement, editor, item_id
- Found: [F-0007](../../findings/F-0007-enabling-a-technology-skips-requirements.md) says yes, but for Return of Rome, from one playtest, and with a file that Python made. [F-0009](../../findings/F-0009-disabled-units-stay-hidden.md) is about units.
- Attempt: 1
- Main measure: in how many of the three runs of the editor's scenario the research of Town Watch is completed in the Dark Age
- Pass: three of three, and in each run Loom can be researched and Wheelbarrow cannot
- Fail: none of three, and in each run Loom can be researched and Wheelbarrow cannot
- Undecided: anything else
- Stop: after 6 games, three of each scenario
- Review: not yet

## Method

Town Watch needs the Feudal Age. Loom needs only the Dark Age, so it shows that switching on works. Wheelbarrow also needs the Feudal Age and no trigger touches it, so it shows that the requirement works. All three are at the Town Center.

1. In the editor, make the scenario `base`: smallest map, player 1 Britons with a Town Center, three Villagers and 5000 of each resource, starting age Dark Age. Player 2 has a Town Center in the far corner. No triggers. Save it.
2. In the editor, add two triggers and save it as `editor`:
   - "Off", without a condition: Enable/Disable Technology for player 1, Town Watch and then Loom, disabled.
   - "On", with the condition Timer 30: the same two, enabled.
3. [tools/scenarios](../../../tools/scenarios/README.md) adds the same two triggers to `base` and saves it as `python`: `uv run scenarios switch BASE PYTHON --technology 8 --technology 22 --seconds 30`. Compare the two files with `uv run scenarios compare EDITOR PYTHON`, and keep the list.
4. Play each scenario three times from the editor's test button, at normal speed, on the current build. Take turns: `editor`, `python`, `editor`, and so on.
5. In each run, note whether each of the three buttons is there, grey or missing, at 10 seconds and at 40 seconds. After 40 seconds click Loom, Town Watch and Wheelbarrow, and wait for two minutes. Note what was completed. Do not advance to the Feudal Age.

A run that crashes, or in which the player advances, does not count and is played again.

The runs of `python` do not decide. If they differ from `editor`, the difference in the files is the first place to look, and that is a new question. If they do not differ, F-0007 is not a fault of our files.

## Deviations
