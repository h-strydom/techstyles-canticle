"""The Libyans stopped at 3 ships of 7, with wood and houses to spare (Naval Warfare in the game, 2026-12-27).

His script counted a kind, and added each later form to it. The game counts the whole line by each of its ids, so
3 Scout Ships counted as 9 (F-0048). This reads the rules that count, as such a game would run them.
"""

import re

import pytest
from mission_reading import rules

from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.limits import later_forms
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings, rome_id

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
TRAINING = [(mission, int(number)) for mission, players in all_settings().items() for number in players]
HAS = 3  # So many of one kind he has.


def _counted(text: str, kind: int) -> int:
    """Give what the goal of a kind holds when he has some of it, and nothing else."""
    line, goals = {kind, *later_forms(kind)}, dict[str, int]()
    pattern = rf"\(up-get-fact unit-type-count-total {kind} (gl-count-\d+)\)"
    (own,) = (str(found.group(1)) for found in re.finditer(pattern, text))
    counting = r"\(((?:up-get-fact unit-type-count-total \d+ gl-|up-modify-goal gl-count)[^)]*)\)"
    for rule in rules(text):
        if not rule.strip().startswith("(true)"):
            continue
        for action in re.finditer(counting, rule):
            words = str(action.group(1)).split()
            if words[0] == "up-get-fact":
                goals[words[3]] = HAS if int(words[2]) in line else 0
            elif words[2] == "g:+":
                goals[words[1]] = goals.get(words[1], 0) + goals.get(words[3], 0)
    return goals[own]


@pytest.mark.parametrize(("mission", "number"), TRAINING)
def test_each_unit_counts_once(mission: str, number: int) -> None:
    text = script_for(wanted(MISSIONS[mission], mission, switched_on()), mission, number)
    for name in all_settings()[mission][str(number)].get("trains", {}):
        assert _counted(text, rome_id(name)) == HAS, name


def _summed(text: str) -> dict[str, list[int]]:
    """Give the ids whose counts end up in each goal, however the sums are chained."""
    found = dict[str, list[int]]()
    facts = r"up-get-fact unit-type-count(?:-total)? (\d+) ([\w-]+)|up-modify-goal ([\w-]+) g:(\S) ([\w-]+)"
    for match in re.finditer(facts, text):
        kind, goal, into, how, more = (str(match.group(place) or "") for place in range(1, 6))
        if kind:
            found[goal] = [int(kind)]
        elif how == "=" and more in found:
            found[into] = [*found[more]]
        elif how == "+" and more in found:
            found[into] = [*found.get(into, []), *found[more]]
    return found


@pytest.mark.parametrize(("mission", "number"), TRAINING)
def test_no_sum_holds_one_line_twice(mission: str, number: int) -> None:
    """The game counts the whole line by each of its ids (F-0048)."""
    text = script_for(wanted(MISSIONS[mission], mission, switched_on()), mission, number)
    for goal, ids in _summed(text).items():
        for place, one in enumerate(ids):
            line = {one, *later_forms(one)}
            assert not [each for each in ids[place + 1 :] if each in line or one in later_forms(each)], (goal, ids)


# The lines that the game counted as one (F-0048), by their first id.
MEASURED = {
    **{281: {531}, 74: {75, 77}, 4: set[int](), 24: {492}, 93: {358, 359}, 38: {283, 569}, 448: set[int]()},
    **{1370: {1372}, 5: set[int](), 39: {474}, 280: {550, 588}, 279: {542}, 1132: {1134}, 873: set[int]()},
    **{7: set[int](), 329: set[int](), 539: {21, 442}, 420: set[int](), 13: {15}, 545: {37}, 17: set[int]()},
}
NOT_PLACED = {473, 691, 11}  # The Legion, the Juggernaught and the Merchant Ship.


@pytest.mark.parametrize("first", MEASURED)
def test_the_lines_of_the_data_are_those_that_the_game_counts(first: int) -> None:
    assert later_forms(first) - NOT_PLACED == MEASURED[first]
