"""Where the view of a mission starts. The game takes your Town Center, or without one your first object in the file."""

import math
from collections import Counter
from pathlib import Path

import pytest

from ror_missions.comfort import Comfort
from ror_missions.goals import PERSONS, you
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name, wanted
from ror_missions.names import object_name
from ror_missions.originals import Object, Original
from scenarios.library import Scenario, opened, saved

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
# What can stand on your side and is no soldier.
NO_SOLDIERS = frozenset(
    {
        *("Flag", "Villager", "House", "Market", "Dock", "Granary", "Storage Pit", "Temple", "Government Center"),
        *("Trade Workshop", "Guard Tower", "Watch Tower", "Medium Wall", "Fortified Wall", "Wonder"),
        *("Heavy Transport", "Light Transport"),
    }
)


def _laid_out(name: str) -> tuple[Original, Scenario, dict[int, int]]:
    original = wanted(load(MISSIONS[name]), name, Comfort())
    scenario, numbers = laid_out(original, name)
    return original, scenario, numbers


def _view(scenario: Scenario, number: int) -> tuple[int | None, int | None]:
    him = scenario.player_manager.players[number]
    return him.initial_player_view_x, him.initial_player_view_y


def _middle(soldiers: list[Object]) -> tuple[float, float]:
    return sum(each.x for each in soldiers) / len(soldiers), sum(each.y for each in soldiers) / len(soldiers)


def test_all_missions_are_looked_at() -> None:
    assert len(MISSIONS) == 61


def _meant(objects: tuple[Object, ...], soldiers: list[Object]) -> Object:
    """Give the one to look at: with villagers, the group that they stand with, and otherwise the middle of the army."""
    if villagers := [each for each in objects if object_name(each.kind) == "Villager"]:
        middle = _middle(villagers)
        soldiers = [each for each in soldiers if math.dist((each.x, each.y), middle) <= 16] or villagers
    else:
        middle = _middle(soldiers)
    return min(soldiers, key=lambda each: math.dist((each.x, each.y), middle))


def _view_is_right(original: Original, scenario: Scenario) -> None:
    person = you(original)
    first = scenario.unit_manager.units[person.number][0]
    centers = [each for each in person.objects if object_name(each.kind) == "Town Center"]
    if centers:
        assert _view(scenario, person.number) == (int(centers[0].x), int(centers[0].y))
        return
    soldiers = [each for each in person.objects if object_name(each.kind) not in NO_SOLDIERS]
    heroes = [each for each in soldiers if object_name(each.kind) in PERSONS]
    meant = heroes[0] if heroes else _meant(person.objects, soldiers)
    assert (first.x, first.y) == (meant.x, meant.y)
    assert _view(scenario, person.number) == (int(meant.x), int(meant.y))


def _numbers_are_right(original: Original, scenario: Scenario, numbers: dict[int, int]) -> None:
    """Triggers name objects by their numbers, so another order must not give them other ones."""
    places = {unit.reference_id: (unit.x, unit.y) for units in scenario.unit_manager.units for unit in units}
    everything = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    count = Counter(thing.id for thing in everything)
    for thing in everything:
        if thing.id in numbers and count[thing.id] == 1:  # A few numbers stand twice in the originals.
            x, y = places[numbers[thing.id]]  # Trees and ruins move onto their squares.
            assert math.dist((x, y), (thing.x, thing.y)) < 2


@pytest.mark.parametrize("name", MISSIONS)
def test_the_view_starts_at_your_town_or_your_army(name: str) -> None:
    original, scenario, numbers = _laid_out(name)  # One at a time: all 61 together take too much memory.
    _view_is_right(original, scenario)
    _numbers_are_right(original, scenario, numbers)


def test_the_saved_file_holds_the_view(tmp_path: Path) -> None:
    _, scenario, _ = _laid_out("voices-of-babylon-5")
    saved(scenario, tmp_path / "it.aoe2scenario")
    again = opened(tmp_path / "it.aoe2scenario")
    assert _view(again, 1) == _view(scenario, 1)
    assert _view(again, 1) != (117, 3)  # The flag.
