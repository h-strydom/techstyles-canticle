"""Where the view of a mission starts.

The game takes your Town Center, or without one your first object in the file. That can be a flag far from your army,
so without a Town Center the hero comes first. Then the group that your villagers stand with, because that is where you
begin, and without villagers the soldier nearest to the middle of the army.
"""

import math

from ror_missions.goals import PERSONS
from ror_missions.names import object_name
from ror_missions.originals import Object, Player
from ror_missions.tree import BUILDINGS, CENTER
from scenarios.library import Scenario

WITH = 16  # Tiles. So near to the middle of your villagers, a soldier stands with them.
# Whatever else can be yours at the start, and is no soldier.
CIVIL = frozenset(
    {
        *BUILDINGS,
        *("Flag", "Villager", "Trade Workshop", "Guard Tower", "Watch Tower", "Medium Wall", "Fortified Wall"),
        *("Heavy Transport", "Light Transport"),
    }
)


def looked_at(person: Player) -> Object | None:
    """Give the object that the view starts at, or nothing when there is neither a town nor a soldier."""
    if centers := [each for each in person.objects if object_name(each.kind) == CENTER]:
        return centers[0]
    soldiers = [each for each in person.objects if object_name(each.kind) not in CIVIL]
    if heroes := [each for each in soldiers if object_name(each.kind) in PERSONS]:
        return heroes[0]
    if villagers := [each for each in person.objects if object_name(each.kind) == "Villager"]:
        x, y = _middle(villagers)
        with_them = [each for each in soldiers if math.dist((each.x, each.y), (x, y)) <= WITH]
        return _nearest(with_them or villagers, (x, y))
    return _nearest(soldiers, _middle(soldiers)) if soldiers else None


def _middle(things: list[Object]) -> tuple[float, float]:
    return sum(each.x for each in things) / len(things), sum(each.y for each in things) / len(things)


def _nearest(things: list[Object], place: tuple[float, float]) -> Object:
    return min(things, key=lambda each: math.dist((each.x, each.y), place))


def in_order(person: Player) -> tuple[Object, ...]:
    """Give the objects of a person with the one that he should see first in front."""
    first = looked_at(person)
    if first is None:
        return person.objects
    return (first, *(each for each in person.objects if each is not first))


def look_at(scenario: Scenario, person: Player) -> None:
    """Write the start view of the scenario itself, which is the same place."""
    if (first := looked_at(person)) is None:
        return
    him = scenario.player_manager.players[person.number]
    him.initial_player_view_x, him.initial_player_view_y = int(first.x), int(first.y)
