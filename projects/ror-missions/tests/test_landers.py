"""Asks of every opponent who lands from ships whether that leaves the rest of his army as it should be."""

import re
from functools import cache

import pytest
from mission_reading import land_of, piece_at

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.landing import Landing
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings, numbers

ALL = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
LANDERS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if "landing" in his
]
ASHORE = Landing((0, 0), (0, 0), 0, 0).inland  # So near to a beach counts as landed.
MAKERS = ("Barracks", "Archery Range", "Stable", "Siege Workshop", "Academy")


@cache
def _script(mission: str, number: int) -> str:
    return script_for(ALL[mission], mission, number)


def _rules(mission: str, number: int) -> list[str]:
    return _script(mission, number).split("(defrule")[1:]


def _beaches(mission: str, number: int) -> list[tuple[int, int]]:
    """Give every beach that the script names."""
    text = _script(mission, number)
    across: list[str] = re.findall(r"set-goal gl-beach-x (\d+)", text)
    down: list[str] = re.findall(r"set-goal gl-beach-y (\d+)", text)
    return [(int(x), int(y)) for x, y in zip(across, down, strict=True)]


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_nobody_who_waits_at_home_counts_as_landed(mission: str, number: int) -> None:
    """Whoever stands near a beach leaves with no wave, so nothing that trains his soldiers stands there."""
    original = ALL[mission]
    land = land_of(original)
    makers = [each for each in original.players[number - 1].objects if object_name(each.kind) in MAKERS]
    for x, y in _beaches(mission, number):
        near = [
            (object_name(each.kind), int(each.x), int(each.y))
            for each in makers
            if (each.x - x) ** 2 + (each.y - y) ** 2 < ASHORE**2
            and piece_at(original, land, each.x, each.y) == piece_at(original, land, x, y)
        ]
        assert not near, f"beach {(x, y)}"


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_his_ship_comes_to_the_harbour_also_when_it_is_built_late(mission: str, number: int) -> None:
    if "harbour" not in all_settings()[mission][str(number)].get("landing", {}):
        return
    (moves,) = (
        rule
        for rule in _rules(mission, number)
        if "set-goal gl-harbour-x" in rule and "up-target-point gl-harbour-x" in rule
    )
    assert "gl-landing-at" not in moves


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_a_ship_that_he_has_to_build_has_a_harbour(mission: str, number: int) -> None:
    """Where the game puts his Dock is not known, so the ship is sent to where his soldiers are."""
    standing = {object_name(each.kind) for each in ALL[mission].players[number - 1].objects}
    if standing & {"Dock", "Light Transport", "Heavy Transport"}:
        return
    assert "harbour" in all_settings()[mission][str(number)].get("landing", {})


ATTACKERS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if "size" in his.get("attack", {})
]


@pytest.mark.parametrize(("mission", "number"), ATTACKERS)
def test_a_late_wave_can_be_smaller_than_the_one_before(mission: str, number: int) -> None:
    """A first wave that is larger than all later ones must not stay the smallest that leaves."""
    settings = all_settings()[mission][str(number)]
    for level in ("standard", "moderate", "hard"):
        values = numbers(level, settings)
        if values["gl-smallest"] <= values["gl-largest"]:
            continue
        (after,) = (rule for rule in _rules(mission, number) if "set-goal gl-smallest" in rule and "gl-order 8" in rule)
        (fewest,) = re.finditer(r"set-goal gl-smallest (\d+)", after)
        assert int(str(fewest[1])) < values["gl-largest"], level


def test_the_elam_raiders_keep_guards_beside_their_artifact() -> None:
    assert any("gl-guarded" in rule for rule in _rules("voices-of-babylon-2", 4))
