"""A town that has eaten what lies beside it, and may not farm, goes for food farther away (#4353).

The rules of its script run here on a model of its town (forage_model.py).
"""

import copy
import math
from functools import cache
from itertools import pairwise

import pytest
from forage_model import BUSH, FISH, Food, Town, Villager
from mission_reading import MISSIONS

from ror_missions.kept import load
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.originals import Original
from ror_missions.settings import all_settings, rome_id

FORAGERS = [("glory-of-greece-1", 3), ("glory-of-greece-1", 4)]
HARD, MODERATE, EASY = 1, 2, 3
HARD_ONLY = "difficulty <= 1"
SALMON, TUNA, WHALE = (str(rome_id(name)) for name in ("Salmon", "Tuna", "Whale"))


@cache
def _script(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _town(mission: str, number: int, *things: tuple[str, int, int], level: int = HARD, food: int = 15) -> Town:
    """Give the town, with what lies so many tiles from its Town Center, unseen if more than four."""
    original = load(MISSIONS[mission])
    (center,) = (e for e in original.players[number - 1].objects if object_name(e.kind) == "Town Center")
    home = (int(center.x), int(center.y))
    town = Town(_script(mission, number), home, level=level, food=food)
    town.things = [Food(kind, (home[0] + x, home[1] + y)) for kind, x, y in things]
    return town


def _seen(town: Town) -> Town:
    for thing in town.things:
        thing.seen = True
    return town


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_a_town_without_food_sends_villagers_to_food_that_it_has_seen(mission: str, number: int) -> None:
    town = _seen(_town(mission, number, (BUSH, 8, 0)))
    town.run(300)
    assert town.gathered
    assert 100 <= town.gathered[0][0] <= 150  # After about two minutes without any.
    # Nobody looks for food in place of what was seen: only when a minute has brought nothing.
    assert not [time for time, _, _ in town.walked if time < town.gathered[0][0] + 50]


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_food_far_away_that_nobody_has_seen_is_found_past_water(mission: str, number: int) -> None:
    town = _town(mission, number, (BUSH, -20, -20))
    east, south = (int(n) for n in town.home)
    town.water = {(east + x, south + y) for x in range(8, 13) for y in range(-6, 7)}  # East, first.
    town.run(120 + 600)
    assert town.gathered
    assert math.dist(town.gathered[0][1], town.home) > 25


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_the_one_who_looks_gets_a_new_place_in_time_and_never_the_same_twice(mission: str, number: int) -> None:
    town = _town(mission, number)
    town.run(900)
    assert town.walked
    times = [time for time, _, _ in town.walked]
    assert max(later - earlier for earlier, later in pairwise(times)) <= 60
    places = [place for _, _, place in town.walked]
    assert all(one != other for one, other in pairwise(places))
    size = load(MISSIONS[mission]).width
    assert all(0 <= x < size and 0 <= y < size and math.dist((x, y), town.home) <= 40 for x, y in places)


@pytest.mark.parametrize("way", [(20, -20), (-20, -20), (0, -28)])
def test_food_at_the_end_of_any_way_is_found(way: tuple[int, int]) -> None:
    town = _town(*FORAGERS[0], (BUSH, *way))
    town.run(1200)
    assert town.gathered


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_two_look_where_many_stand_idle(mission: str, number: int) -> None:
    town = _town(mission, number)
    town.villagers = [Villager((town.home[0] + 2, town.home[1]), idle=True) for _ in range(8)]
    town.run(150)
    first = {who for time, who, _ in town.walked if time == town.walked[0][0]}
    assert len(first) == 2


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_food_far_from_where_it_is_brought_gets_a_place_to_bring_it_beside_it(mission: str, number: int) -> None:
    far = _seen(_town(mission, number, (BUSH, -28, 0)))
    far.run(400)
    stores = [at for name, at in far.buildings if name != "center"]
    assert stores
    assert all(math.dist(at, far.things[0].at) <= 10 for at in stores)
    assert len(stores) == 1
    near = _seen(_town(mission, number, (BUSH, 7, 0)))
    near.run(400)
    assert [name for name, _ in near.buildings] == ["center"]


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_a_town_whose_food_comes_in_stays_at_home(mission: str, number: int) -> None:
    town = _seen(_town(mission, number, (BUSH, 8, 0)))
    town.run(600, income=1)
    assert not town.gathered
    assert not town.walked


@pytest.mark.parametrize("level", [MODERATE, EASY])
def test_below_hard_a_town_never_goes(level: int) -> None:
    """The owner: "Yes, on Hard only", also for a town that starves."""
    town = _seen(_town(*FORAGERS[0], (BUSH, 8, 0), level=level, food=0))
    town.run(1800)
    assert not town.gathered
    assert not town.walked
    assert [name for name, _ in town.buildings] == ["center"]  # No Granary and no Storage Pit.


def _below_hard(mission: str, number: int, original: Original) -> list[str]:
    """Give the rules of a script that can run on Easy and Moderate."""
    rules = script_for(original, mission, number).split("(defrule")[1:]
    return [rule.split("\n)")[0] for rule in rules if f"({HARD_ONLY})" not in rule.split("\n=>")[0]]


@pytest.mark.parametrize("number", sorted(all_settings()["glory-of-greece-1"]))
def test_easy_and_moderate_play_claiming_territory_as_without_what_hard_adds(
    number: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    mission, original = "glory-of-greece-1", load(MISSIONS["glory-of-greece-1"])
    with_it = _below_hard(mission, int(number), original)
    plain = copy.deepcopy(all_settings()[mission][number])
    _ = plain.pop("on_hard", None)
    _ = plain.get("town", {}).pop("forages", None)
    monkeypatch.setitem(all_settings()[mission], number, plain)
    assert with_it == _below_hard(mission, int(number), original)


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_fish_in_deep_water_is_no_food_for_a_villager_and_fish_at_the_shore_is(mission: str, number: int) -> None:
    deep = _seen(_town(mission, number, (SALMON, 8, 0), (TUNA, 9, 0), (WHALE, 10, 0)))
    deep.run(300)
    assert not deep.gathered
    assert deep.walked
    shore = _seen(_town(mission, number, (SALMON, 8, 0), (FISH, 9, 0)))
    shore.run(300)
    assert shore.gathered


@pytest.mark.parametrize(("mission", "number"), FORAGERS)
def test_looking_for_food_leaves_the_goal_of_the_waves_alone(mission: str, number: int) -> None:
    town = _town(mission, number)
    town.run(300)
    assert (town.goals["gl-goal-x"], town.goals["gl-goal-y"]) == (7, 7)


def test_no_other_town_goes_foraging() -> None:
    others = [
        (mission, int(number))
        for mission, players in all_settings().items()
        for number in players
        if (mission, int(number)) not in FORAGERS and "town" in players[number]
    ]
    assert not [each for each in others if "gl-forage" in _script(*each)]
