"""What the review of the repairs after the first looks in the game found (#4284, #4286)."""

import math
import re

import pytest
from mission_reading import MISSIONS, rules

from ror_missions import opponents
from ror_missions.conversion import switched
from ror_missions.kept import load
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.our_scripts import NUMBERS
from ror_missions.settings import all_settings, presses, rome_id
from ror_missions.shores import MAKERS

CANAAN, IONIAN = ("ascent-of-egypt-12", 2), ("the-first-punic-war-3", 3)


def _script(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


@pytest.mark.parametrize(("mission", "number"), [CANAAN, ("glory-of-greece-2", 2)])
def test_the_gather_point_is_set_for_every_form_of_a_building(mission: str, number: int) -> None:
    """A search for units takes only those of that very id (F-0048), and in the Bronze Age a Barracks is 132."""
    player = load(MISSIONS[mission]).players[number - 1]
    gathers = "\n".join(rule for rule in rules(_script(mission, number)) if "gl-door-x" in rule)
    for name in {object_name(t.kind) for t in player.objects if object_name(t.kind) in MAKERS}:
        for form in switched((name,), "buildings"):
            assert f"(up-find-local c: {form} c: 40)" in gathers, (name, form)


def _wait(rule: str) -> bool:
    return "gl-ready g:< gl-wave-size" in rule


@pytest.mark.parametrize(
    ("mission", "number"),
    [IONIAN, ("imperium-romanum-1", 4), ("ave-caesar-1", 3), ("the-rise-of-rome-2", 2), ("voices-of-babylon-4", 2)],
)
def test_whoever_lands_trains_without_waiting_for_villagers(mission: str, number: int) -> None:
    assert not [rule for rule in rules(_script(mission, number)) if "(train " in rule and _wait(rule)]


def test_only_the_kinds_of_the_wave_wait_and_never_under_attack_or_on_easy() -> None:
    text = _script(*CANAAN)
    trains = [rule for rule in rules(text) if "(train " in rule and "gl-count-" in rule]
    assert [rule for rule in trains if _wait(rule)]
    zeroed = [rule.partition("=>")[0] for rule in rules(text) if "(set-goal gl-spare-at 0)" in rule]
    assert any("(town-under-attack)" in facts for facts in zeroed)
    assert any("(difficulty >= 3)" in facts for facts in zeroed)
    ships = _script("ascent-of-egypt-10", 2)
    assert not [rule for rule in rules(ships) if f"(train {rome_id('Light Transport')})" in rule and _wait(rule)]


def test_guards_who_start_at_a_door_stay_there() -> None:
    """Two buildings of the Canaanites have a guard who starts at the door."""
    mission, number = CANAAN
    player = load(MISSIONS[mission]).players[number - 1]
    makers = [(t.x, t.y) for t in player.objects if object_name(t.kind) in MAKERS]
    guards = [
        (t.x, t.y)
        for t in player.objects
        if object_name(t.kind) in {"Bowman", "Improved Bowman", "Clubman", "Axeman", "Scout", "Chariot"}
        and any(math.dist((t.x, t.y), maker) <= 3 for maker in makers)
    ]
    assert guards
    door_rules = [rule for rule in rules(_script(mission, number)) if "gl-door-foe" in rule]
    assert door_rules
    for x, y in guards:
        spared = f"(set-goal gl-back-x {int(x)})\n    (set-goal gl-back-y {int(y)})"
        assert any(spared in rule for rule in door_rules), (x, y)
    assert f"{NUMBERS['object-data-distance']} c:<= 1)" in "".join(door_rules)


def test_men_who_are_still_out_do_not_count_for_the_next_wave() -> None:
    """With survivors in the town of the person everybody at home could leave."""
    mine = rules(_script(*CANAAN))
    flag = f"(up-remove-objects 1 {NUMBERS['object-data-group-flag']} == wave)"
    (count,) = (rule for rule in mine if "(up-modify-goal gl-ready g:= gl-found)" in rule)
    before = mine[mine.index(count) - 1]
    assert flag in count or flag in before
    pick = "".join(rule for rule in mine if "(up-compare-goal gl-ready g:>= gl-wave-size)" in rule)
    assert flag in pick
    assert "(up-modify-group-flag 0 c: wave)" not in pick  # They keep their mark, and join the new wave.


def test_the_riches_make_each_wave_at_most_half_more_than_the_last() -> None:
    text = _script(*CANAAN)
    assert "(up-modify-goal gl-last g:= gl-wave-size)" in text
    assert "(up-modify-goal gl-extra-most c:* 3)" in text
    assert "(up-modify-goal gl-extra-most g:= gl-last)" in text


# What a rule of the places and doors names. Everything else of a town that does not press stays as without them.
OF_PLACES = re.compile(r"gl-(door|back|quiet|seen|called|busy|yard)")


def _others(text: str) -> list[str]:
    return [rule.partition("(defconst")[0].strip() for rule in rules(text) if not OF_PLACES.search(rule)]


@pytest.mark.parametrize(
    ("mission", "number"),
    [
        (mission, int(number))
        for mission, players in all_settings().items()
        for number, his in players.items()
        if "trains" in his and not presses(his)
    ],
)
def test_who_does_not_press_only_gets_his_men_to_make_way(
    mission: str, number: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """That men make way is wanted in every mission. Nothing else of these changes with it."""
    with_places = _script(mission, number)

    def nowhere(*_: object) -> list[object]:
        return []

    monkeypatch.setattr(opponents, "places", nowhere)
    without = _script(mission, number)
    assert _others(with_places) == _others(without)
    assert "gl-spare-at" not in with_places


def test_nobody_leaves_a_door_while_an_enemy_is_near_it_or_near_his_place() -> None:
    mine = rules(_script(*CANAAN))
    sends = [rule for rule in mine if "gl-door-foe <= 0" in rule and "up-target-point gl-back-x" in rule]
    assert sends
    for rule in sends:
        assert re.search(r"\(goal gl-busy-\d+ 0\)", rule.partition("=>")[0]), rule
