# The scenario editor against Python: working list

For the owner and an agent, side by side, with the editor of AoE2 DE open. The editor is the reference. Fill in the lines `Answer`. An answer that counts becomes a [finding](findings/README.md). A test in the game that counts needs a [plan](../standards/experiments.md#run-2) first.

"Python" is AoE2ScenarioParser 0.9.9, which writes scenario version 1.59. "The makers" are 227 scenarios from 42 campaign files that come with the game, counted on 2026-12-25. Nine more could not be read, and 17 campaign files are locked. The makers may have used an older editor, or tools of their own. So they show what is usual, not what the editor of today writes.

What Python offers and what the makers use stands in [records.json](../tools/scenarios/records.json), one record for each condition, effect and setting. Write what we learn about one of them there too, in its places `editor`, `game` and `findings`. `uv run scenarios compare` compares two files, also their bytes.

The names of the tabs come from the game's text file. Correct the order when the editor is open.

## 1. Technologies

The files say: Python writes this effect as the makers do. All 262 of theirs have a player, a technology and enabled as 0 or 1. In 254 the technology stands a second time in the field `item_id`, as Python also does.

| Look at | Answer |
|---|---|
| Triggers, Enable/Disable Technology. Which fields are there, and what do they say in a new effect? Python fills in player 1, technology 16 (Anarchy) and enabled. | |
| Can a technology of another civilization, or no technology at all, be chosen? Python accepts any number, also player 99. | |
| Make the scenarios of [EXP-20261225-01](experiments/EXP-20261225-01-switching-a-technology-on/plan.md) and compare the files. Which fields differ? | |
| Play them as the plan says. Can Town Watch and Wheelbarrow be researched in the Dark Age? | |
| Options, Disable Technology: switch Loom off there, and on by trigger. Does it come back? The makers do this 6 times, and 36 times they switch off and on by trigger. | |
| Research Technology: is there a box to force it, and is it on in a new effect? The makers have it on in 661 of 4408. | |
| Condition Research Technology in a looping trigger that adds 1 to a variable. Does it count every second ([F-0008](findings/F-0008-research-condition-stays-true.md))? The makers have 46 such triggers, none of which also switches the technology. | |

## 2. Map and Terrain

| Look at | Answer |
|---|---|
| Save a new, empty scenario before you change anything. Compare it with the empty one from Python. Which fields differ, and is the version still 1.59? | |
| Press the test button, and compare the file before and after. Does it save the file again, and what changes? | |
| Is the list of data sets in its header the same? Python lists 17 of them, the makers only 2 to 7 ([F-0003](findings/F-0003-ror-saves-need-data-set-11.md)). | |

## 3. Players

| Look at | Answer |
|---|---|
| Starting age: which choices are there, and what does each write? Python has 2 for every player, and the makers use other numbers too. | |

## 4. Units

| Look at | Answer |
|---|---|
| Can you place four Militia on one tile by hand ([F-0005](findings/F-0005-one-unit-for-each-tile.md))? | |
| Can you place a Mill on a berry bush by hand ([F-0006](findings/F-0006-create-object-needs-free-ground.md))? | |

## 5. Global Victory

The first of the nine unnamed bytes of [F-0002](findings/F-0002-header-byte-ends-a-ror-mission.md) equals the setting Conquest in all 227 scenarios of the makers: 128 times on, 99 times off. So it is probably a second copy of that setting. Python offers neither. With Custom chosen in Python, both stay on. The makers have Conquest off in 90 of their 102 scenarios with Custom.

| Look at | Answer |
|---|---|
| Choose Conquest, then Custom, and save each. Do the byte and `conquest_required` change together? | |
| With Custom chosen, is there still a box for Conquest? | |
| Play Custom with both on, and with both off, and defeat the last enemy. Which one ends? | |

## 6. Options, Messages, Cinematics, Diplomacy

| Look at | Answer |
|---|---|
| Change one setting at a time, save, compare. Which settings does Python not offer? | |

## 7. Triggers, the other effects and conditions

| Look at | Answer |
|---|---|
| Enable/Disable Object: switch Crossbowman off, then research the technology. Is the button missing ([F-0009](findings/F-0009-disabled-units-stay-hidden.md))? The files show no odd value. The makers have 320 of these effects. | |
| Create Object, Militia, four times on one tile. How many come? The makers do this in 18 triggers, so they may expect it to work. | |
| Create Object, Mill, on a berry bush. Does it come? | |
| Modify Attribute, Population, -0.5. Does the box take it ([F-0012](findings/F-0012-triggers-cannot-halve-population.md))? Python turns it into -1. The makers never set Population. | |
| Modify Attribute, Hit Points, 50. What stands in `quantity_float`? The makers have -1.0 there for whole numbers, Python has "not a number". | |
| Modify Attribute, Work Rate, 0. Are `quantity` -1 and `quantity_float` 0.0? The makers have this 119 times in 18 scenarios. Python changes such an effect when it opens and saves the file ([F-0026](findings/F-0026-parser-reads-zero-as-minus-one.md)). | |
| One trigger with the conditions Own Objects, Own Fewer Objects, Destroy Object, Object Selected, Object Has Target, Object Visible, Object Not Visible and Object HP. Compare. Python fills in player 1 in fields that these do not show. The makers have -1 there in all 124 scenarios of version 1.55 and newer. | |
| The same for Units Garrisoned and Variable Value (Python: timer 10), Chance (inverted 0), Bring Object to Area (AI signal 0). | |
| The same for the effects Tribute, Modify Resource, Change View and Change Color Mood. | |
| Then every other condition and effect: its fields, and what it says when new. | |
