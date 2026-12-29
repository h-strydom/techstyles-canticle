"""Every mission, read from the built file: what a player starts with and can reach, beside the original.

Each difference needs a line with a reason in start_differences.json, and a line that no longer holds fails too.
"""

from collections import Counter

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from built_missions import Condition, Effect, Read, Reading, readings
from mission_reading import MISSIONS

from ror_missions import tree
from ror_missions.kept import load
from ror_missions.limits import last_age
from ror_missions.names import civilization_name, object_name
from ror_missions.opponents import has_town
from ror_missions.originals import AGES, Player
from ror_missions.start_differences import listed, ours

STOCK = ("food", "wood", "gold", "stone")
TRIGGER_STOCK = {0: "food", 1: "wood", 2: "stone", 3: "gold"}  # As a trigger counts them.
ADD = 2
FOOD_FACTOR, MULTIPLY = 189, 4  # What a source of food gives: the sign of sources that last longer.
AT_THE_START = 60  # Seconds.


def _at_the_start(triggers: tuple[Read, ...]) -> dict[int, Counter[str]]:
    """Add up what triggers give or take from a player by the clock alone, at the start."""
    found: dict[int, Counter[str]] = {}
    for trigger in triggers:
        clocks = [each for each in trigger.conditions if each.condition_type == ConditionId.TIMER]
        levels = [each for each in trigger.conditions if each.condition_type == ConditionId.DIFFICULTY_LEVEL]
        by_the_clock = len(clocks) + len(levels) == len(trigger.conditions)
        early = all(each.timer <= AT_THE_START for each in clocks)
        if not (trigger.enabled and by_the_clock and early and not trigger.looping):
            continue
        for effect in trigger.effects:
            assert effect.effect_type != EffectId.TRIBUTE, trigger.name
            if effect.effect_type == EffectId.MODIFY_RESOURCE and effect.tribute_list in TRIGGER_STOCK:
                assert effect.operation == ADD, trigger.name
                assert not levels, f"`{trigger.name}` gives by the level, and the rules show one start for all"
                his = found.setdefault(effect.source_player, Counter())
                his[TRIGGER_STOCK[effect.tribute_list]] += int(effect.quantity)
    return found


def _longer(triggers: tuple[Read, ...]) -> Counter[int]:
    return Counter(
        effect.source_player
        for trigger in triggers
        for effect in trigger.effects
        if effect.effect_type == EffectId.MODIFY_RESOURCE
        and effect.tribute_list == FOOD_FACTOR
        and effect.operation == MULTIPLY
    )


def _original(player: Player) -> dict[str, int]:
    start = AGES.index(player.age)
    standing = {object_name(thing.kind) for thing in player.objects} & set(tree.BUILDINGS)
    reach = tree.reach(civilization_name(player.civilization), min(start, 3), player.switched_off, standing)
    stock = (player.food, player.wood, player.gold, player.stone)
    return {
        **dict(zip(STOCK, stock, strict=True)),
        "population": player.population,
        "start age": start,
        "last age": reach.age,
    }


def _read(reading: Reading) -> tuple[list[dict[str, int]], Counter[int]]:
    """Give what each player has in the built file, with the triggers of the start."""
    written = reading.written
    gifts = _at_the_start(reading.triggers)
    found = list[dict[str, int]]()
    for number, taker in enumerate(written.players, start=1):
        standing = {each.kind for each in written.objects if each.owner == number}
        given = gifts.get(number, Counter())
        stock = {each: held + given[each] for each, held in zip(STOCK, taker.stock, strict=True)}
        found.append(
            {
                **stock,
                "population": taker.population,
                "start age": taker.age,
                "last age": last_age(taker, standing),
            }
        )
    return found, _longer(reading.triggers)


@pytest.fixture(scope="module")
def built() -> dict[str, tuple[list[dict[str, int]], Counter[int]]]:
    return {name: _read(reading) for name, reading in readings(MISSIONS).items()}


@pytest.mark.parametrize("name", MISSIONS)
def test_each_difference_of_the_start_is_listed_with_a_reason(
    name: str, built: dict[str, tuple[list[dict[str, int]], Counter[int]]]
) -> None:
    for player, there in zip(load(MISSIONS[name]).players, built[name][0], strict=True):
        theirs = _original(player)
        differs = {key: value for key, value in there.items() if value != theirs[key]}
        said = {key: value for key, value in ours(name, player.number).items() if value != theirs[key]}
        assert differs == said, f"player {player.number}"
        # A line of one mission that says what the original says is stale.
        own = listed()["missions"].get(name, {}).get(str(player.number), {})
        assert all(value != theirs[key] for key, value in own.items() if key != "why"), f"player {player.number}"


def test_a_gift_at_the_start_that_depends_on_the_level_is_seen() -> None:
    gift = Read(
        name="gift on Hard",
        enabled=1,
        looping=0,
        conditions=(Condition(ConditionId.TIMER, -1, -1, 1), Condition(ConditionId.DIFFICULTY_LEVEL, -1, -1, -1)),
        effects=(Effect(EffectId.MODIFY_RESOURCE, 2, -1, -1, 1, ADD, 100),),
    )
    with pytest.raises(AssertionError, match="level"):
        _ = _at_the_start((gift,))


def test_every_reason_says_something() -> None:
    assert all(why.strip() for why in listed()["reasons"].values())


def test_every_line_of_the_list_has_a_mission_a_player_and_a_reason() -> None:
    entries = [
        (name, int(number), line) for name, players in listed()["missions"].items() for number, line in players.items()
    ]
    assert all(1 <= number <= len(load(MISSIONS[name]).players) for name, number, _ in entries)
    assert {line["why"] for _, _, line in entries} | {listed()["everywhere"]["why"]} == set(listed()["reasons"])


@pytest.mark.parametrize("name", MISSIONS)
def test_sources_last_longer_once_for_each_town_and_never_for_you(
    name: str, built: dict[str, tuple[list[dict[str, int]], Counter[int]]]
) -> None:
    """One trigger for all levels, and one more for Hard (rules/README.md, "Sources that last longer")."""
    towns = {player.number: 2 for player in load(MISSIONS[name]).players if has_town(player, name)}
    assert built[name][1] == towns
    assert 1 not in towns
