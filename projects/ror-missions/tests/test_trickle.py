"""The owner, 2026-12-27: an enemy who attacks and has no economy gets resources from his buildings."""

import math
from collections import Counter

import pytest
from mission_reading import ended

from ror_missions.camps import BUILDINGS
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.limits import price
from ror_missions.names import object_name
from ror_missions.settings import SHARES, all_settings, rome_id
from ror_missions.trickle import CIVILIAN, FEW, Gift, cost, gift
from scenarios.library import Trigger

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
OPPONENTS = [(mission, int(number)) for mission, players in all_settings().items() for number in players]
LEVEL = 19  # The condition Difficulty Level.
DIFFICULTIES = {4: "standard", 3: "standard", 2: "moderate", 1: "hard", 0: "hard", -1: "hard"}  # Easiest to Extreme.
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
        attack = his.get("attack")
        # Whoever only leaves when you take his thing does not attack by himself, unless he raids beside it.
        if (
            attack is not None
            and his.get("trains")  # Red in Island Hopping trains nobody (the owner), so he needs nothing.
            and ("follows" not in attack or "raids" in his)
            and ("town" not in his or his.get("town", {}).get("trickle"))
            and owns & makers
        ):
            owed.add((mission, number))
    assert set(TAKERS) == owed
    assert ("ascent-of-egypt-11", 2) in owed  # So the list is not empty.


def test_whoever_has_a_town_gets_none() -> None:
    towns = [each for each in TAKERS if "town" in all_settings()[each[0]][str(each[1])]]
    assert towns == [("reign-of-the-hittites-2", 5)]  # The Gutians, who lived on nothing (#4319).
    assert ("glory-of-greece-6", 2) not in TAKERS  # The Spartan Army builds nothing.
    assert ("reign-of-the-hittites-2", 2) in TAKERS  # Babylon raids late, and its buildings pay for it (#4308).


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
        assert sum(in_a_pause) == pytest.approx(sum(wave) * his.get("gifts", 1), rel=0.05), level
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


def _waves(mission: str, number: int, level: str, buildings: range) -> list[int]:
    """Say when his first six waves leave, when each of them is lost and he pays for another. He starts full."""
    given, player = _taken(mission, number), MISSIONS[mission].players[number - 1]
    wave, pause = cost(player, all_settings()[mission][str(number)], level)
    stock = [float(each) for each in given.limits[level]]
    brought = [given.of_one(level, place) for place in buildings]
    left, due, time, leaves = [*wave], pause, 0, list[int]()
    while len(leaves) < 6 and time < 40_000:
        time += 1
        if not time % given.seconds:
            for one in brought:
                for resource, amount in enumerate(one):
                    stock[resource] += amount if stock[resource] < given.limits[level][resource] else 0
        for resource, needed in enumerate(left):
            paid = min(needed, stock[resource])
            left[resource], stock[resource] = needed - paid, stock[resource] - paid
        if time >= due and max(left) < 0.5:
            leaves.append(time)
            left, due = [*wave], time + pause
    return leaves


@pytest.mark.parametrize(("mission", "number"), TAKERS)
def test_losing_half_of_his_buildings_makes_his_next_waves_later(mission: str, number: int) -> None:
    """A stock without a limit would pay for wave after wave, and a lost building would change nothing."""
    count = len(_taken(mission, number).buildings)
    if count == 1:
        return
    for level in SHARES:
        whole = _waves(mission, number, level, range(count))
        half = _waves(mission, number, level, range(0, count, 2))
        assert half[2] > whole[2], level  # Already the third one.
        assert half[5] >= 1.3 * whole[5], level


@pytest.mark.parametrize(("mission", "number"), TAKERS)
def test_his_stock_stops_at_about_one_wave_and_holds_the_dearest_thing(mission: str, number: int) -> None:
    given, player = _taken(mission, number), MISSIONS[mission].players[number - 1]
    his = all_settings()[mission][str(number)]
    for level in SHARES:
        wave, _ = cost(player, his, level)
        prices = [price(rome_id(name)) for name in his.get("trains", {})]
        dearest = [max(one[each] for one in prices) for each in range(4)]
        for resource, limit in enumerate(given.limits[level]):
            assert limit == max(math.ceil(wave[resource]), dearest[resource]), (level, resource)


@pytest.mark.parametrize("mission", sorted({mission for mission, _ in TAKERS}))
def test_each_building_has_a_trigger_that_gives_while_it_is_his(mission: str) -> None:
    original = MISSIONS[mission]
    scenario, numbers = ended(mission, original)
    triggers = scenario.trigger_manager.triggers
    for number in (number for other, number in TAKERS if other == mission):
        given = _taken(mission, number)
        theirs = [each for each in triggers if f"({number}): building " in each.name]
        owed = [
            (numbers[building], resource, given.of_one(level, place)[resource], given.limits[level][resource])
            for level in SHARES
            for place, building in enumerate(given.buildings)
            for resource in range(4)
            if given.of_one(level, place)[resource]
        ]
        built = list[tuple[int, int, int, int]]()
        for each in theirs:
            assert not each.enabled
            assert each.looping
            _, his, stock, *few = each.conditions
            assert [(one.quantity, one.object_type) for one in few] == ([(FEW, CIVILIAN)] if given.town else [])
            (gives,) = each.effects
            assert his.source_player == stock.source_player == gives.source_player == number
            assert stock.inverted == 1  # Only while he has less.
            assert stock.attribute == gives.tribute_list
            built.append((his.unit_object, stock.attribute, int(gives.quantity), int(stock.quantity)))
        assert sorted(built) == sorted(owed)


def _asked(trigger: Trigger) -> list[tuple[int, int]]:
    return [(each.quantity, max(each.inverted, 0)) for each in trigger.conditions if each.condition_type == LEVEL]


def _runs(asked: list[tuple[int, int]], difficulty: int) -> bool:
    return all((difficulty == quantity) != bool(inverted) for quantity, inverted in asked)


@pytest.mark.parametrize("mission", sorted({mission for mission, _ in TAKERS}))
def test_on_each_difficulty_exactly_one_level_is_paid(mission: str) -> None:
    scenario, _ = ended(mission, MISSIONS[mission])
    triggers = scenario.trigger_manager.triggers
    for number in (number for other, number in TAKERS if other == mission):
        starts = [each for each in triggers if f"({number}): the buildings bring what " in each.name]
        for difficulty, level in DIFFICULTIES.items():
            (start,) = (each for each in starts if _runs(_asked(each), difficulty))
            assert level in start.name
            started = [triggers[effect.trigger_id] for effect in start.effects]
            assert all(f"on {level}" in each.name for each in started)


def _made_by(name: str) -> str:
    return "Archery Range" if name == "Composite Bowman" else "Stable"


def test_the_izumo_replace_those_who_stand_at_the_start_where_a_wave_takes_them() -> None:
    """They have 19 Composite Bowmen. Counted as Bowmen they would be trained once more."""
    his = all_settings()["yamato-4"]["2"]
    player = MISSIONS["yamato-4"].players[1]
    have = Counter(object_name(each.kind) for each in player.objects)
    stand = {"Improved Bowman": have["Composite Bowman"], "Cavalry": have["Cavalry"]}  # Asked for by the first form.
    assert his.get("trains", {}) == stand
    attack = his.get("attack", {})
    centre = attack.get("around", [0, 0])
    for name in his.get("trains", {}):
        makers = [each for each in player.objects if object_name(each.kind) == _made_by(name)]
        assert makers
        assert all(math.dist((each.x, each.y), centre) <= attack.get("within", 0) for each in makers)
