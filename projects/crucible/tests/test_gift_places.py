"""What a battle gives at the start stands close to the Town Center, inside its walls, on every map."""

import math
from dataclasses import replace
from itertools import product

import pytest

from crucible.battle import Battle, Player
from crucible.civs.model import Effect
from crucible.field import YOU, Field, Kind
from crucible.give.model import Gift
from crucible.maps.archetypes import ARCHETYPES
from crucible.maps.seats import SIZES
from crucible.melee import glory
from crucible.melee.save import Save
from crucible.melee.yours import Yours
from crucible.places import closed_to
from crucible.scenario_gifts import given

NEAR = 12  # tiles from the Town Center


def everything() -> Yours:
    """Give what a player takes along who bought every upgrade to a high level, with every mastery."""
    bought = {each.id: each.top or 30 for each in glory.upgrades().values() if each.can_be_given}
    return glory.with_upgrades(Yours(), Save(upgrades=bought, mastered=tuple(bought)))


def battle_on(kind: str, players: int, wall: str, seed: int) -> Battle:
    mine = everything()
    you = Player("Britons", 1, commands=mine.commands)
    others = tuple(Player("Franks", number) for number in range(2, players + 1))
    stands = (
        *((Kind(name.lower()), YOU) for name in mine.builds),
        *((Kind(name.lower()), 0) for name in mine.wild),
    )
    dials = (("start", wall),)
    return Battle(seed=seed, mark=1, players=(you, *others), kind=kind, dials=dials, stands=stands)


def check(battle: Battle, field: Field) -> None:
    gifts, spots = given(battle, field)
    start = field.start(YOU)
    closed = closed_to(field, start)
    assert sum(each.count for each in gifts[YOU] if isinstance(each, Gift)) >= 20
    for x, y in spots[YOU]:
        assert math.dist((x + 0.5, y + 0.5), (start.x, start.y)) <= NEAR
        assert (x, y) not in closed  # free, and a way leads there from the Town Center: inside the walls


@pytest.mark.parametrize(("kind", "players"), list(product(ARCHETYPES, SIZES)), ids=str)
def test_every_walled_map_takes_every_upgrade(kind: str, players: int) -> None:
    battle = battle_on(kind, players, ("palisade", "stone")[players % 2], players)
    check(battle, battle.field())


def test_far_more_units_than_there_is_room_for_never_stop_a_battle() -> None:
    many = Effect("start_units", on=("Villager (Male)",), value=20_000)
    battle = Battle(seed=1, mark=1, players=(Player("Britons", 1, (many,)), Player("Franks", 2)))
    gifts, spots = given(battle, battle.field())
    assert sum(each.count for each in gifts[YOU] if isinstance(each, Gift)) == 20_000
    assert spots[YOU]


def test_the_camps_and_the_mill_stand_at_what_they_are_for() -> None:
    def nearest(field: Field, at: Kind, *kinds: Kind) -> float:
        place = next(each for each in field.things if each.player == YOU and each.kind is at)
        return min(math.dist((place.x, place.y), (each.x, each.y)) for each in field.things if each.kind in kinds)

    plain = Battle(seed=3, mark=1)
    for seed in range(1, 8):
        battle = replace(
            battle_on("arabia", 2, "open", seed),
            stands=((Kind.LUMBER_CAMP, YOU), (Kind.MILL, YOU), (Kind.MINING_CAMP, YOU)),
        )
        field = battle.field()
        assert nearest(field, Kind.LUMBER_CAMP, Kind.TREE) < 4
        assert nearest(field, Kind.MILL, Kind.BERRIES, Kind.DEER, Kind.BOAR, Kind.SHEEP) < 4
        assert nearest(field, Kind.MINING_CAMP, Kind.GOLD) < 4
    assert plain.stands == ()
