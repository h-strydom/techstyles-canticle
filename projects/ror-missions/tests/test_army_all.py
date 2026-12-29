"""Asks of every opponent whether his army gets better, and who is left as he is."""

import re
from collections import Counter
from dataclasses import replace
from typing import cast

import pytest
from mission_reading import rules
from test_army import ARMIES, MISSIONS, army, every_army

from ror_missions import tree
from ror_missions.army_defaults import with_army
from ror_missions.bowmen import with_bowmen
from ror_missions.conversion import left_out, new_object
from ror_missions.cursor import UnreadableError
from ror_missions.kept import load
from ror_missions.limits import later_forms
from ror_missions.names import civilization_name
from ror_missions.opponents import general, outposts, script_for
from ror_missions.originals import AGES
from ror_missions.settings import SHARES, Settings, all_settings, numbers, rome_id
from ror_missions.tree import reach
from ror_missions.waves import leader

# Opponents with a town who attack, and whose army stays as it is, with the reason.
STAY = {
    "their sheet keeps them weak or small": {
        *(("imperium-romanum-2", 3), ("reign-of-the-hittites-3", 2), ("voices-of-babylon-2", 3)),
        ("voices-of-babylon-3", 4),
    },
    "a mission that teaches farming": {("ascent-of-egypt-6", 2)},
    "in the Stone Age for good": {("glory-of-greece-1", 3)},
    "the Shang lack the one step of their ships": {("yamato-2", 2)},
    "after the Iron Age they have every upgrade": {("the-rise-of-rome-2", 2), ("the-rise-of-rome-6", 3)},
}


OPPONENTS = [(mission, int(number)) for mission, players in all_settings().items() for number in players]


def _his(mission: str, number: int) -> Settings:
    return with_army(all_settings()[mission][str(number)], load(MISSIONS[mission]).players[number - 1])


def test_every_town_that_attacks_gets_better_or_is_named() -> None:
    attacks = {
        (mission, int(number))
        for mission, players in all_settings().items()
        for number, his in players.items()
        if {"town", "attack", "trains"} <= his.keys() and "follows" not in his.get("attack", {})
    }
    assert attacks - set(ARMIES) == set[tuple[str, int]]().union(*STAY.values())
    assert set(ARMIES) <= attacks


@every_army
def test_the_late_army_is_better_than_the_early_one(mission: str, number: int) -> None:
    start = numbers("moderate", _his(mission, number))["gl-first"]
    early, late = army(mission, number, "moderate", start), army(mission, number, "moderate", 120 * 60)
    assert late.researches > early.researches or late.forms() != early.forms()


@every_army
def test_the_table_costs_him_no_food_beside_his_soldiers(mission: str, number: int) -> None:
    """It gives technologies by triggers, and kinds in place of older ones. So no wave can be later or smaller."""
    if "army" in all_settings()[mission][str(number)]:
        pytest.skip("its own steps, which the model holds")
    for step in _his(mission, number).get("army", []):
        assert not {"trains", "builds", "siege", "gather"} & step.keys()


@every_army
def test_what_is_free_after_the_iron_age_is_not_asked_for(mission: str, number: int) -> None:
    assert AGES.index(load(MISSIONS[mission]).players[number - 1].age) < len(AGES) - 1


@every_army
def test_what_training_waited_for_still_holds(mission: str, number: int) -> None:
    """The steps write the rules that train anew, and whatever held a soldier back before must do so still."""
    original, his = load(MISSIONS[mission]), _his(mission, number)
    without = cast("Settings", cast("object", {name: value for name, value in his.items() if name != "army"}))
    leads = leader(original, original.players[number - 1], mission)
    after = general(his, leads)
    for before in rules(general(without, leads)):
        if not (train := re.search(r"\(train \d+\)", before)):
            continue
        (now,) = (rule for rule in rules(after) if train[0] in rule)
        for fact in before.partition("=>")[0].strip().split("\n"):
            assert fact.strip() in now, (train[0], fact)


# The original names a technology that gives a soldier after that soldier.
CALLED = {
    **{"Battle Axe": "Axeman", "Broad Sword": "Broad Swordsman", "Long Sword": "Long Swordsman"},
    **{"Improved Bow": "Improved Bowman", "Composite Bow": "Composite Bowman"},
    **{"War Elephants": "War Elephant", "Elephant Archers": "Elephant Archer"},
}


def _can_have(people: str) -> set[str]:
    found = reach(people, len(tree.AGES) - 1, standing=tree.BUILDINGS)
    return {name for kind in found.things for name in kind}


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_nothing_is_asked_for_that_his_people_lack(mission: str, number: int) -> None:
    his, player = _his(mission, number), load(MISSIONS[mission]).players[number - 1]
    asked = [*his.get("researches", [])]
    for step in his.get("army", []):
        asked += [*step.get("researches", []), *step.get("instead", {})]
    called = {CALLED.get(name, name) for name in asked}
    assert called <= _can_have(""), "a name that the tree does not know"
    assert called <= _can_have(civilization_name(player.civilization))


def test_a_people_that_we_do_not_know_is_refused() -> None:
    """Asked for by another spelling, a people would lack nothing."""
    player = replace(load(MISSIONS["ascent-of-egypt-10"]).players[1], civilization=99)
    with pytest.raises(UnreadableError):
        _ = with_army(all_settings()["ascent-of-egypt-10"]["2"], player)


def _script_wants(text: str, level: str, place: int) -> int:
    difficulty = {"standard": "(difficulty >= 3)", "moderate": "(difficulty == 2)", "hard": "(difficulty <= 1)"}[level]
    goal = f"(set-goal gl-wanted-{place} "
    found = [rule for rule in rules(text) if difficulty in rule and goal in rule]
    return int(found[0].partition(goal)[2].partition(")")[0])


def _script_counts(text: str, place: int) -> set[int]:
    """Give the forms of which a standing soldier counts against the number of this place."""
    goal, found, places = f"gl-count-{place}", set[int](), {place}
    places |= {int(str(found[1])) for found in re.finditer(rf"\(up-modify-goal {goal} g:\+ gl-count-(\d+)\)", text)}
    for rule in rules(text):
        if any(
            re.search(rf"\(up-modify-goal gl-count-{each} |unit-type-count-total \d+ gl-count-{each}\)", rule)
            for each in places
        ):
            for first in (int(str(match[1])) for match in re.finditer(r"unit-type-count-total (\d+) ", rule)):
                found |= {first, *later_forms(first)}  # The game counts the line by its first id.
    return found


@pytest.mark.parametrize("level", SHARES)
@every_army
def test_at_the_start_he_trains_as_many_as_without_the_steps(mission: str, number: int, level: str) -> None:
    player = load(MISSIONS[mission]).players[number - 1]
    standing = Counter(new_object(thing.kind) for thing in player.objects if not left_out(thing.kind))
    his = _his(mission, number)
    text = script_for(load(MISSIONS[mission]), mission, number)
    sheet = with_bowmen(all_settings()[mission][str(number)], player)  # Whom he trains, without the steps.
    without = numbers(level, {**sheet, "posts": outposts(player, his)})
    for place, name in enumerate(his.get("trains", {}), start=1):
        before = max(0, without[f"gl-wanted-{place}"] - standing[rome_id(name)])
        counted = sum(standing[form] for form in _script_counts(text, place))
        assert max(0, _script_wants(text, level, place) - counted) == before, name
