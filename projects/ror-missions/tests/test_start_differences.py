"""Every mission, read from the built file: what a player starts with and can reach, beside the original.

Each difference needs a line with a reason in start_differences.json, and a line that no longer holds fails too.
"""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import MISSIONS

from ror_missions import tree
from ror_missions.comfort import switched_on
from ror_missions.kept import load
from ror_missions.layout import convert
from ror_missions.limits import last_age
from ror_missions.names import civilization_name, object_name
from ror_missions.opponents import has_town
from ror_missions.originals import AGES, Player
from ror_missions.start_differences import listed, ours
from ror_missions.written import read_written
from scenarios.library import Scenario, opened

STOCK = ("food", "wood", "gold", "stone")
TRIGGER_STOCK = {0: "food", 1: "wood", 2: "stone", 3: "gold"}  # As a trigger counts them.
ADD = 2
FOOD_FACTOR, MULTIPLY = 189, 4  # What a source of food gives: the sign of sources that last longer.
AT_THE_START = 60  # Seconds.


def _at_the_start(scenario: Scenario) -> dict[int, Counter[str]]:
    """Add up what triggers give or take from a player by the clock alone, at the start."""
    found: dict[int, Counter[str]] = {}
    for trigger in scenario.trigger_manager.triggers:
        clock = all(
            each.condition_type == ConditionId.TIMER and each.timer <= AT_THE_START for each in trigger.conditions
        )
        if not (trigger.enabled and clock and not trigger.looping):
            continue
        for effect in trigger.effects:
            assert effect.effect_type != EffectId.TRIBUTE, trigger.name
            if effect.effect_type == EffectId.MODIFY_RESOURCE and effect.tribute_list in TRIGGER_STOCK:
                assert effect.operation == ADD, trigger.name
                his = found.setdefault(effect.source_player, Counter())
                his[TRIGGER_STOCK[effect.tribute_list]] += int(effect.quantity)
    return found


def _longer(scenario: Scenario) -> Counter[int]:
    return Counter(
        effect.source_player
        for trigger in scenario.trigger_manager.triggers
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


def _read(name: str, folder: Path) -> tuple[list[dict[str, int]], Counter[int]]:
    """Build a mission, and give what each player has in the file, with the triggers of the start."""
    path = convert(MISSIONS[name], folder, switched_on())
    written, scenario = read_written(path), opened(path)
    gifts = _at_the_start(scenario)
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
    return found, _longer(scenario)


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> dict[str, tuple[list[dict[str, int]], Counter[int]]]:
    """Build all missions side by side, because one after the other takes some minutes."""
    folder = tmp_path_factory.mktemp("starts")
    with ProcessPoolExecutor(max_workers=4) as pool:
        return dict(zip(MISSIONS, pool.map(_read, MISSIONS, [folder] * len(MISSIONS)), strict=True))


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
