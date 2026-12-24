# EXP-20261225-01: In AoE2 DE, can a player research a technology that a trigger switched off and on again, although its age is missing, when the editor made the scenario?

- Searched: technology, enable, disable, requirement, editor, item_id
- Found: [F-0007](../../findings/F-0007-enabling-a-technology-skips-requirements.md) says yes, but for Return of Rome, from one playtest, and with a file that Python made. [F-0009](../../findings/F-0009-disabled-units-stay-hidden.md) is about units.
- Attempt: 1
- Main measure: in how many of the four runs of the editor's scenarios, `editor` and `editor-swapped`, the technology under test is completed in the Dark Age
- Pass: four of four, and every run is valid
- Fail: none of four, and every run is valid
- Undecided: anything else
- Stop: after 7 games: `base` once, `editor` twice, `editor-swapped` twice, `python` twice
- Review: an independent reviewer, 2026-12-25. Changed: a run of `base` without triggers, a scenario with the two technologies swapped, rules for a valid run and for a crash, a look at the files before playing, the start from the menu and not from the editor, times on the game clock, and no conclusion about Return of Rome.

## Method

Town Watch and Wheelbarrow both need the Feudal Age. Loom needs only the Dark Age, so it shows that switching on works. All three are at the Town Center. The technology under test is Town Watch in `editor` and `python`, and Wheelbarrow in `editor-swapped`. The other one is untouched, and shows that the requirement works.

A run is valid when all of this holds:

- At 10 seconds neither Loom nor the technology under test can be started.
- After 40 seconds Loom is completed.
- The untouched technology cannot be started.
- The player is still in the Dark Age at the end.

1. In the editor, make the scenario `base`: smallest map, player 1 Britons with a Town Center, three Villagers and 5000 of each resource, starting age Dark Age. Player 2 is a computer player without an AI script and with 0 resources, and has a Town Center in the far corner. All Techs is off, nothing is disabled in Options, and the victory is Conquest. No triggers. Save it. Play it once: Loom can be started, and Town Watch and Wheelbarrow cannot. If not, stop and correct the scenario before anything else.
2. In the editor, add two triggers to `base` and save it as `editor`:
   - "Off", without a condition: Enable/Disable Technology for player 1, Town Watch and then Loom, disabled.
   - "On", with the condition Timer 30: the same two, enabled.

   Make `editor-swapped` in the same way from `base`, with Wheelbarrow in place of Town Watch in both triggers. Town Watch is untouched there.
3. [tools/scenarios](../../../tools/scenarios/README.md) adds the triggers of `editor` to `base` and saves it as `python`: `uv run scenarios switch BASE PYTHON --technology 8 --technology 22 --seconds 30`. Then compare, and keep the lists:
   - `uv run scenarios compare EDITOR PYTHON --limit 100000`
   - `uv run scenarios compare BASE EDITOR --limit 100000`, and the same for `python` and `editor-swapped`. Before playing, `editor` and `python` both hold the technologies 8 and 22 for player 1, enabled 0 and then 1, and the timer 30. `editor-swapped` holds 213 in place of 8.
4. Play on the current build at normal speed, from Single Player, Standard Mode, Custom Scenario. Do not use the test button of the editor, because it probably saves the file again. Never open or save `python` in the editor. No cheats and no loaded saves. Take turns: `editor`, `python`, `editor-swapped`, and again.
5. All times are on the game clock. Select the Town Center again before each look. At 10 seconds and at 40 seconds, note for each of the three buttons whether it is there, grey or missing.
   - At 10 seconds, also click Loom and the technology under test, and note whether the game accepts it.
   - After 40 seconds, click Loom, the technology under test and the untouched one, one at a time. Note whether each is accepted. Wait until the queue is empty: the three take 125 seconds together. Note what was completed. Do not advance to the Feudal Age.

A crash is recorded. Before a click on the technology under test, the run is played again. After such a click it is not, and the result is undecided.

The runs of `python` do not decide. If they differ from `editor`, the difference in the files is the first place to look, and that is a new question. If they do not differ, the Python file behaves like the editor's in AoE2 DE. This says nothing about F-0007, which is about Return of Rome ([FND-6](../../../standards/findings.md#fnd-6)).

## Deviations
