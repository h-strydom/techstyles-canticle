"""Asks of every opponent with ships whether they leave the rest of his army alone, and whether he can build a Dock."""

import math
import re
from functools import cache

import pytest
from mission_reading import land_of, piece_at

from ror_missions.camps import BUILDINGS
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.landing import Landing
from ror_missions.layout import short_name
from ror_missions.names import object_name, terrain_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings, numbers
from ror_missions.shores import WARSHIPS

ALL = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
LANDERS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if "landing" in his
]
ASHORE = Landing((0, 0), (0, 0), 0, 0).inland  # So near to a beach counts as landed.
MAKERS = ("Barracks", "Archery Range", "Stable", "Siege Workshop", "Academy")
NARROWEST = 12  # A smaller circle may miss whoever has just come ashore.
TO_UNLOAD = 30  # Seconds beside the way itself.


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
        (after,) = (rule for rule in _rules(mission, number) if "set-goal gl-smallest" in rule and "gl-left 1" in rule)
        (fewest,) = re.finditer(r"set-goal gl-smallest (\d+)", after)
        assert int(str(fewest[1])) < values["gl-largest"], level


def test_the_elam_raiders_keep_guards_beside_their_artifact() -> None:
    rules = _rules("voices-of-babylon-2", 4)
    assert any("(up-create-group 0 0 c: guard)" in rule for rule in rules)
    (boards,) = (rule for rule in rules if "up-create-group 0 0 c: landing)" in rule)
    assert "g:== gl-guard-mark" in boards


@pytest.mark.parametrize(
    ("mission", "number"),
    [
        (mission, int(number))
        for mission, players in all_settings().items()
        for number, his in players.items()
        if "Dock" in his.get("town", {}).get("builds", {})
    ],
)
def test_whoever_has_to_build_a_dock_sees_a_beach(mission: str, number: int) -> None:
    """In the game a Dock came only at a beach that the computer player had seen. A Clubman sees 4 tiles far."""
    original = ALL[mission]
    names = [terrain_name(kind) for kind in original.terrain]
    spots = [divmod(place, original.width)[::-1] for place in range(len(names))]
    water = {spot for spot, name in zip(spots, names, strict=True) if "water" in name.lower()}
    beside = [(across, down) for across in (-1, 0, 1) for down in (-1, 0, 1)]
    beaches = [
        (x, y)
        for (x, y), name in zip(spots, names, strict=True)
        if "beach" in name.lower() and any((x + across, y + down) in water for across, down in beside)
    ]
    his = original.players[number - 1].objects
    assert any(math.hypot(thing.x - x, thing.y - y) <= 4 for thing in his for x, y in beaches)


TRANSPORT_SPEED = 1.4  # Tiles in a second of the game: the Light Transport in the data of Return of Rome.
NOT_SOLDIERS = (BUILDINGS - set(MAKERS)) | WARSHIPS | {"Light Transport", "Heavy Transport"}


def _value(mission: str, number: int, name: str) -> int:
    found: list[str] = re.findall(rf"\(defconst {name} (\d+)\)", _script(mission, number))
    assert len(found) == 1
    return int(found[0])


def _ship_starts(mission: str, number: int) -> tuple[float, float] | None:
    """Give where the passengers board: the harbour, or else where the ship or its Dock stands."""
    if haven := all_settings()[mission][str(number)].get("landing", {}).get("harbour"):
        return haven[0], haven[1]
    standing = ALL[mission].players[number - 1].objects
    for kind in ("Light Transport", "Heavy Transport", "Dock"):
        for each in standing:
            if object_name(each.kind) == kind:
                return each.x, each.y
    return None


def _from_the_way(point: tuple[float, float], one: tuple[float, float], other: tuple[float, float]) -> float:
    (x, y), (ax, ay), (bx, by) = point, one, other
    across, down = bx - ax, by - ay
    length = across**2 + down**2
    share = max(0, min(1, ((x - ax) * across + (y - ay) * down) / length)) if length else 0
    return math.dist(point, (ax + share * across, ay + share * down))


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_who_is_on_his_way_aboard_is_not_taken_for_landed(mission: str, number: int) -> None:
    """Whoever is in the circle of a beach is sent to fight, again and again. So it holds no way to the ship."""
    original, start = ALL[mission], _ship_starts(mission, number)
    if start is None:
        return
    circle = _value(mission, number, "landing-inland")
    assert circle >= NARROWEST
    land = land_of(original)
    theirs = [
        (each.x, each.y)
        for each in original.players[number - 1].objects
        if object_name(each.kind) not in NOT_SOLDIERS and piece_at(original, land, each.x, each.y) >= 0
    ]
    for beach in _beaches(mission, number):
        inside = [
            (round(x), round(y))
            for x, y in theirs
            if piece_at(original, land, x, y) != piece_at(original, land, *beach)
            and _from_the_way(beach, (x, y), start) <= circle
        ]
        assert not inside, f"beach {beach}, circle {circle}"


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_the_ship_has_the_time_to_reach_the_beach(mission: str, number: int) -> None:
    if (start := _ship_starts(mission, number)) is None:
        return
    farthest = max(math.dist(start, beach) for beach in _beaches(mission, number))
    assert _value(mission, number, "landing-sails") >= farthest / TRANSPORT_SPEED + TO_UNLOAD


def test_the_elam_raiders_leave_no_hero_out_whom_they_never_name() -> None:
    """They attack nobody by land, and only the rules of waves name the hero."""
    assert not [rule for rule in _rules("voices-of-babylon-2", 4) if "== hero" in rule]


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_his_ship_waits_on_water(mission: str, number: int) -> None:
    """Five waited on the tile of their Dock, where no ship can lie."""
    text = _script(mission, number)
    found = [re.search(rf"\(set-goal gl-harbour-{axis} (\d+)\)", text) for axis in "xy"]
    if found[0] and found[1]:
        x, y = int(found[0][1]), int(found[1][1])
        assert land_of(ALL[mission])[y * ALL[mission].width + x] < 0, (x, y)
        docks = [e for player in ALL[mission].players for e in player.objects if object_name(e.kind) == "Dock"]
        assert all(max(abs(int(each.x) - x), abs(int(each.y) - y)) > 1 for each in docks), (x, y)


def test_the_archers_of_the_first_punic_war_are_near_enough_to_board() -> None:
    plan = all_settings()["the-first-punic-war-3"]["3"].get("landing", {})
    start = _ship_starts("the-first-punic-war-3", 3)
    assert start
    ranges = [e for e in ALL["the-first-punic-war-3"].players[2].objects if object_name(e.kind) == "Archery Range"]
    assert all(math.dist(start, (each.x, each.y)) <= plan.get("near", 30) for each in ranges)


def test_whoever_was_set_ashore_is_not_picked_for_a_wave_as_well() -> None:
    """A Bowman at the Yamato got the order of an errand and that of a wave in one pass."""
    leaving = [rule.partition("=>") for rule in _rules("yamato-6", 2)]
    # One search, from its start to the next one: it may go on in a second rule.
    searches = "".join(actions for facts, _, actions in leaving if "gl-next-wave" in facts)
    picking = [each for each in searches.split("(up-full-reset-search)") if "up-find-local c: 913 g: gl-siege" in each]
    assert picking
    assert all("(up-remove-objects 1 73 == landed)" in each for each in picking)
