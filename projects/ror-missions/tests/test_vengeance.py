"""Vengeance: the Hittite Army attacks over water.

The user, 2026-12-29: "purple never attacks with it's ships or lands", then "let it attack with ships at least". A guide
had said that it practically never comes, and his word replaces that.
"""

from functools import cache

import pytest
from script_model.model import Model
from script_model.opponents import LEVELS, opponent
from script_model.play import Record, play
from script_model.state import PASS, Assumptions

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.reach import Ground, pieces
from ror_missions.settings import all_settings
from ror_missions.shores import _sea as sea  # pyright: ignore[reportPrivateUsage]  # The tiles of his sea.
from ror_missions.shores import camp, shore

PURPLE = "voices-of-babylon-3.4"
MINUTE = 60


@cache
def _waves(level: str) -> Record:
    return play(opponent(PURPLE), level, Assumptions())


def _sails(level: str) -> list[tuple[int, int]]:
    return [(each.second, each.size) for each in _waves(level).left if each.group == "wave"]


@pytest.mark.parametrize(
    ("level", "earliest", "latest", "first", "largest"),
    [("standard", 21, 25, 1, 4), ("moderate", 14, 17, 2, 6), ("hard", 10, 13, 3, 8)],
)
def test_his_ships_come_sooner_and_larger_the_harder_the_level(
    level: str, earliest: int, latest: int, first: int, largest: int
) -> None:
    sails = _sails(level)
    assert len(sails) >= 3
    assert earliest * MINUTE <= sails[0][0] <= latest * MINUTE
    assert sails[0][1] == first
    assert max(men for _, men in sails) <= largest


def test_his_water_is_the_water_at_your_camp() -> None:
    mission = {short_name(each): each for each in all_missions(KEPT)}["voices-of-babylon-3"]
    original = load(mission)
    purple = next(each for each in original.players if each.number == 4)
    assert purple.name == "Hittite Army"
    assert shore(original, purple) in set(sea(original, purple))
    x, y = camp(original)
    assert min(max(abs(x - a), abs(y - b)) for a, b in sea(original, purple)) <= 16


def _round() -> list[tuple[int, int]]:
    plan = all_settings()["voices-of-babylon-3"]["4"].get("patrols")
    assert plan
    return plan["round"]


def test_the_places_of_the_round_are_on_his_island() -> None:
    mission = {short_name(each): each for each in all_missions(KEPT)}["voices-of-babylon-3"]
    original = load(mission)
    purple = next(each for each in original.players if each.number == 4)
    everything = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
    ground = Ground("original", original.width, original.terrain, [(t.kind, t.x, t.y) for t in everything])
    foot = pieces(ground, "foot")
    centre = next(thing for thing in purple.objects if object_name(thing.kind) == "Town Center")
    home = foot[int(centre.y + 3) * original.width + int(centre.x)]
    round_ = _round()
    assert len(round_) >= 4
    assert {foot[y * original.width + x] for x, y in round_} == {home}


@pytest.mark.parametrize(("level", "men"), [("standard", 3), ("moderate", 4), ("hard", 5)])
def test_a_patrol_walks_the_round(level: str, men: int) -> None:
    model = Model(opponent(PURPLE), LEVELS[level], Assumptions())
    for minute in (10, 20, 30):
        while model.state.time < minute * MINUTE:
            model.run(model.state.time + PASS)
        places = set[tuple[int, int]]()
        while model.state.time < (minute + 3) * MINUTE:
            model.run(model.state.time + PASS)
            walking = [man for man in model.state.men if man.flag == model.state.names["patrol"]]
            assert len(walking) == men
            places |= {(round(man.x), round(man.y)) for man in walking}
        assert {(x, y) for x, y in _round()} <= places


def test_nobody_else_has_a_patrol() -> None:
    have = [(mission, n) for mission, each in all_settings().items() for n, his in each.items() if "patrols" in his]
    assert have == [("voices-of-babylon-3", "4")]


def test_the_patrol_comes_home_when_the_town_is_attacked() -> None:
    rules = [" ".join(rule.split()) for rule in opponent(PURPLE).text.split("(defrule")]
    home = [rule for rule in rules if "(town-under-attack)" in rule and "up-copy-point gl-patrol-x gl-home-x" in rule]
    assert len(home) == 1


@pytest.mark.parametrize(
    ("level", "earliest", "latest", "most"), [("standard", 30, 37, 4), ("moderate", 22, 25, 6), ("hard", 16, 19, 8)]
)
def test_he_lands_later_than_his_ships_come(level: str, earliest: int, latest: int, most: int) -> None:
    landings = [(each.second, each.size) for each in _waves(level).left if each.group == "landing"]
    assert earliest * MINUTE <= landings[0][0] <= latest * MINUTE
    assert landings[0][0] > _sails(level)[0][0]
    assert landings[0][1] >= 4
    assert max(size for _, size in landings) <= most


def test_his_transport_waits_on_the_water_of_his_docks() -> None:
    mission = {short_name(each): each for each in all_missions(KEPT)}["voices-of-babylon-3"]
    original = load(mission)
    purple = next(each for each in original.players if each.number == 4)
    landing = all_settings()["voices-of-babylon-3"]["4"].get("landing", {})
    x, y = landing.get("harbour", [0, 0])
    assert (x, y) in set(sea(original, purple))
    assert all(abs(x - each) <= 20 for each, _ in _round()[:1])  # Beside his camp, where his soldiers are.
