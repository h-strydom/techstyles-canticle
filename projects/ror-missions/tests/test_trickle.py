"""The owner, 2026-12-27: an enemy who attacks and has no economy gets resources from his buildings."""

import pytest
from mission_reading import ended

from ror_missions.camps import BUILDINGS
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import SHARES, all_settings
from ror_missions.signals import trickle_signal
from ror_missions.trickle import Gift, cost, gift

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
OPPONENTS = [(mission, int(number)) for mission, players in all_settings().items() for number in players]
MAKERS = frozenset({"Barracks", "Archery Range", "Stable", "Siege Workshop", "Academy", "Temple"})


def _gift(mission: str, number: int) -> Gift | None:
    return gift(MISSIONS[mission].players[number - 1], mission)


TAKERS = [(mission, number) for mission, number in OPPONENTS if _gift(mission, number)]


def _taken(mission: str, number: int) -> Gift:
    found = _gift(mission, number)
    assert found
    return found


def test_whoever_attacks_without_a_town_and_can_train_gets_them() -> None:
    owed = set[tuple[str, int]]()
    for mission, number in OPPONENTS:
        his = all_settings()[mission][str(number)]
        owns = {object_name(each.kind) for each in MISSIONS[mission].players[number - 1].objects}
        makers = {"Dock"} if his.get("attack", {}).get("how") == "ships" else MAKERS
        if "attack" in his and "town" not in his and owns & makers:
            owed.add((mission, number))
    assert set(TAKERS) == owed
    assert ("ascent-of-egypt-11", 2) in owed  # So the list is not empty.


def test_whoever_has_a_town_gets_none() -> None:
    assert not [each for each in TAKERS if "town" in all_settings()[each[0]][str(each[1])]]
    assert ("glory-of-greece-6", 2) not in TAKERS  # The Spartan Army builds nothing.
    for mission, number in OPPONENTS:
        sends = f"(set-signal {trickle_signal(0, number)})" in script_for(MISSIONS[mission], mission, number)
        assert sends == ((mission, number) in TAKERS), (mission, number)


@pytest.mark.parametrize(("mission", "number"), TAKERS)
def test_every_building_brings_the_same_and_something(mission: str, number: int) -> None:
    given, player = _taken(mission, number), MISSIONS[mission].players[number - 1]
    standing = [thing.id for thing in player.objects if object_name(thing.kind) in BUILDINGS]
    assert list(given.buildings) == standing
    for level in SHARES:
        each = [given.of_one(level, place) for place in range(len(given.buildings))]
        totals = [sum(one) for one in each]
        assert min(totals) >= 1
        assert max(totals) - min(totals) <= 1
        assert tuple(map(sum, zip(*each, strict=True))) == given.levels[level]


@pytest.mark.parametrize(("mission", "number"), TAKERS)
def test_his_buildings_fill_his_waves_and_half_of_them_do_not(mission: str, number: int) -> None:
    given, player = _taken(mission, number), MISSIONS[mission].players[number - 1]
    his = all_settings()[mission][str(number)]
    half = range(0, len(given.buildings), 2)
    for level in SHARES:
        wave, pause = cost(player, his, level)
        in_a_pause = [amount * pause / given.seconds for amount in given.levels[level]]
        assert sum(in_a_pause) == pytest.approx(sum(wave), rel=0.05), level
        if len(given.buildings) > 1:
            left = sum(sum(given.of_one(level, place)) for place in half)
            assert left <= 0.7 * sum(given.levels[level]), level


@pytest.mark.parametrize(("mission", "number"), TAKERS)
def test_a_higher_level_gets_more(mission: str, number: int) -> None:
    given = _taken(mission, number)
    standard, moderate, hard = (sum(given.levels[level]) for level in ("standard", "moderate", "hard"))
    assert standard < moderate < hard


def test_a_fleet_gets_wood_and_soldiers_get_their_price() -> None:
    food, wood, stone, gold = _taken("glory-of-greece-6", 3).levels["moderate"]
    assert wood
    assert not food + stone + gold
    food, wood, stone, gold = _taken("ascent-of-egypt-11", 2).levels["moderate"]
    assert min(food, wood, gold) > 0  # Ships, and the soldiers of the voyages.
    assert not stone


@pytest.mark.parametrize("mission", sorted({mission for mission, _ in TAKERS}))
def test_each_building_has_a_trigger_that_gives_while_it_stands(mission: str) -> None:
    original = MISSIONS[mission]
    scenario, numbers = ended(mission, original)
    triggers = scenario.trigger_manager.triggers
    for number in (number for other, number in TAKERS if other == mission):
        given = _taken(mission, number)
        theirs = [each for each in triggers if f"({number}): building " in each.name]
        assert len(theirs) == len(SHARES) * len(given.buildings)
        assert not [each for each in theirs if each.enabled or not each.looping]
        stands = [each.conditions[1] for each in theirs]
        assert all(condition.inverted == 1 for condition in stands)
        assert sorted(condition.unit_object for condition in stands) == sorted(
            numbers[building] for building in given.buildings for _ in SHARES
        )
        starts = [each for each in triggers if f"({number}): the buildings bring what " in each.name]
        assert [each.conditions[0].ai_signal for each in starts] == [trickle_signal(n, number) for n in range(3)]
        assert sum(len(each.effects) for each in starts) == len(theirs)
