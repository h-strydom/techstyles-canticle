"""What the review of #4285 and #4286 found: victory buildings, calm towns, villagers, goals, crowding and wood."""

import re

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.army import kinds
from ror_missions.army_defaults import with_army
from ror_missions.kept import load
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.production import ECONOMY, GROWS, SPARE_WOOD, TRAINS_AT, order, weights
from ror_missions.settings import all_settings, presses, rome_id

OPPONENTS = [(mission, int(number)) for mission, players in all_settings().items() for number in players]
CANAAN = ("ascent-of-egypt-12", 2)
# What a building that trains costs in wood, at the most.
DEAREST = 200


def _script(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _counted() -> list[tuple[str, int, str]]:
    """Name every kind of building that trains and that a condition of a mission wants razed."""
    return [
        (mission, number, object_name(condition.object_kind))
        for mission, number in OPPONENTS
        for player in load(MISSIONS[mission]).players
        for condition in player.conditions
        if condition.player == number
        and condition.kind in {"destroy all", "destroy several"}
        and object_name(condition.object_kind) in TRAINS_AT
    ]


@pytest.mark.parametrize(("mission", "number", "kind"), _counted())
def test_no_building_that_must_be_razed_is_added(mission: str, number: int, kind: str) -> None:
    """In the Fujiwara Revolts you win when no Barracks is left. A second one is one more that you did not expect."""
    sheet = all_settings()[mission][str(number)].get("town", {}).get("builds", {})
    built = [rule for rule in rules(_script(mission, number)) if "gl-built 1" in rule]
    assert not [rule for rule in built if f"(build {rome_id(kind)})" in rule], (kind, sheet)


def test_a_town_goes_for_as_many_buildings_with_one_kind_forbidden() -> None:
    """Its other kinds take the places."""
    his = all_settings()[CANAAN[0]]["2"].copy()
    his["counted"] = ["Barracks"]
    found = weights(his)
    assert found
    assert "Barracks" not in found
    assert len(order(found)) == ECONOMY[-1][1]


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_who_does_not_press_has_none_of_the_new_rules(mission: str, number: int) -> None:
    if presses(all_settings()[mission][str(number)]):
        return
    text = _script(mission, number)
    # Weak towns go on past survivors too since #4309, so `gl-free` and `gl-held` are theirs.
    for new in ("gl-target ", "gl-over ", "gl-more-", "gl-sent ", "gl-window ", "gl-floor "):
        assert f"(defconst {new}" not in text, new


def test_villagers_are_trained_for_two_thirds_of_a_pause() -> None:
    text = _script(*CANAAN)
    assert "(up-modify-goal gl-window g:= gl-pause)" in text
    assert "(up-modify-goal gl-window c:/ 3)" in text
    (saving,) = (rule for rule in rules(text) if "gl-saves-from)" in rule and "set-goal gl-saving 1" in rule)
    assert "(up-compare-goal gl-villagers g:>= gl-floor)" in saving
    assert "(up-modify-goal gl-floor c:* 2)" in text


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_no_goal_is_beyond_the_older_limit(mission: str, number: int) -> None:
    """A goal is 1 to 512 before the Definitive Edition, and nobody has shown more for Return of Rome."""
    goals = re.findall(r"\(defconst gl-[\w-]+ (\d+)\)", _script(mission, number))
    assert max(map(int, goals)) <= 512


def test_the_extra_soldiers_leave_room_for_siege_healers_and_transports() -> None:
    """With the population full, what he does not have more of would never be trained again."""
    text = _script(*CANAAN)
    assert "(up-get-fact population-headroom 0 gl-room)" in text
    assert "(up-get-fact housing-headroom 0 gl-part)" in text
    (stops,) = (rule for rule in rules(text) if "(set-goal gl-over 0)" in rule)
    assert "(up-compare-goal gl-room g:<= gl-reserve)" in stops
    names = list(kinds(with_army(all_settings()[CANAAN[0]]["2"], load(MISSIONS[CANAAN[0]]).players[1])))
    kept = [place for place, name in enumerate(names, start=1) if name not in GROWS]
    assert kept  # His Stone Throwers at least.
    for place in kept:
        assert f"(up-modify-goal gl-part g:= gl-wanted-{place})" in text
        assert f"(up-modify-goal gl-part g:- gl-count-{place})" in text
        assert f"gl-more-{place} g:+" not in text


def test_a_building_takes_only_wood_to_spare_and_stops_nobody() -> None:
    builds = [rule.partition("(defconst")[0] for rule in rules(_script(*CANAAN)) if "gl-built 1" in rule]
    assert builds
    assert SPARE_WOOD - DEAREST >= 100  # A Farm and a House can still be paid.
    for rule in builds:
        assert f"(wood-amount >= {SPARE_WOOD})" in rule
        assert "gl-saving" not in rule
        assert "gatherer" not in rule
