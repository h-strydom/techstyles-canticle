"""The goal of a battle, read back from the scenario."""

from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.object_support import Civilization  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.battle import Battle, Player
from crucible.field import Kind
from crucible.goals import GOALS
from crucible.maps.check_ways import around
from crucible.maps.walk import reachable
from crucible.scenario_file import write
from scenarios.library import Scenario, Trigger, opened

THREE = (Player("Britons", 1), Player("Franks", 2), Player("Goths", 3))
WITH_ALLY = (Player("Britons", 1), Player("Teutons", 1), Player("Franks", 2))
KING, TOWN_CENTER, WONDER = 434, 109, 276
ACTIVATE_TRIGGER = 8
KILL_OBJECT = 14
CHANGE_VARIABLE = 56


def built(folder: Path, goal: str, players: tuple[Player, ...] = THREE) -> Scenario:
    path = folder / "battle.aoe2scenario"
    write(Battle(seed=1, mark=1, players=players, goal=goal), path)
    return opened(path)


def outs(scenario: Scenario) -> dict[int, Trigger]:
    """Give the triggers that take a player out, by the player."""
    cleared = clears(scenario)
    return {
        player: trigger
        for player, clear in cleared.items()
        for trigger in scenario.trigger_manager.triggers
        if any(e.effect_type == ACTIVATE_TRIGGER and e.trigger_id == clear.trigger_id for e in trigger.effects)
    }


def clears(scenario: Scenario) -> dict[int, Trigger]:
    """Give the triggers that take away all a player has, by the player."""
    found: dict[int, Trigger] = {}
    for trigger in scenario.trigger_manager.triggers:
        for effect in trigger.effects:
            if effect.effect_type == KILL_OBJECT:
                found[effect.source_player] = trigger
    return found


def of_kind(scenario: Scenario, player: int, kind: int) -> list[int]:
    return [u.reference_id for u in scenario.unit_manager.get_player_units(player) if u.unit_const == kind]


@pytest.mark.parametrize("goal", ["conquer", "king", "raze"])
def test_the_game_says_the_goal_in_the_words_of_the_card(tmp_path: Path, goal: str) -> None:
    scenario = built(tmp_path, goal)
    assert GOALS[goal].text in scenario.message_manager.instructions
    assert any(t.display_as_objective and GOALS[goal].text in t.description for t in scenario.trigger_manager.triggers)


def test_conquering_needs_no_trigger_of_ours(tmp_path: Path) -> None:
    scenario = built(tmp_path, "conquer")
    assert not outs(scenario)
    assert not any(of_kind(scenario, n, KING) for n in (1, 2, 3))


@pytest.mark.parametrize("players", [THREE, WITH_ALLY], ids=["two enemies", "an ally and an enemy"])
def test_an_enemy_is_out_when_his_king_dies(tmp_path: Path, players: tuple[Player, ...]) -> None:
    scenario = built(tmp_path, "king", players)
    enemies = [n for n, each in enumerate(players, start=1) if each.team != 1]
    assert sorted(outs(scenario)) == enemies
    for number, each in enumerate(players, start=1):
        assert len(of_kind(scenario, number, KING)) == (number in enemies), each.civ
    for number, trigger in outs(scenario).items():
        assert [c.unit_object for c in trigger.conditions] == of_kind(scenario, number, KING)


def test_an_enemy_is_out_when_he_has_no_town_center_left(tmp_path: Path) -> None:
    scenario = built(tmp_path, "raze")
    assert sorted(outs(scenario)) == [2, 3]
    for number, trigger in outs(scenario).items():
        first, rest = trigger.conditions
        assert [first.unit_object] == of_kind(scenario, number, TOWN_CENTER)
        assert (rest.object_list, rest.source_player, rest.quantity) == (TOWN_CENTER, number, 0)


@pytest.mark.parametrize("goal", ["king", "raze"])
def test_an_enemy_who_is_out_stays_cleared_and_counts_as_fallen(tmp_path: Path, goal: str) -> None:
    """Units step out of a building after it was cleared, and the game may not call him defeated."""
    scenario = built(tmp_path, goal)
    for number, trigger in outs(scenario).items():
        assert [(e.variable, e.quantity) for e in trigger.effects if e.effect_type == CHANGE_VARIABLE] == [
            (number - 1, 1)
        ]
        assert clears(scenario)[number].looping


@pytest.mark.parametrize("goal", ["king", "raze"])
def test_he_is_cleared_only_after_the_script_saw_him_out(tmp_path: Path, goal: str) -> None:
    """The script measures once in a second, and what is cleared must come after that."""
    for trigger in clears(built(tmp_path, goal)).values():
        assert not trigger.enabled
        assert [c.timer for c in trigger.conditions if c.timer > 1]


def test_no_computer_player_builds_a_wonder_and_only_conquest_wins(tmp_path: Path) -> None:
    scenario = built(tmp_path, "conquer", WITH_ALLY)
    players = scenario.player_manager.players
    assert all(WONDER in (players[n].disabled_buildings or []) for n in (2, 3))
    assert scenario.option_manager.victory_condition == 1


def test_each_player_has_the_civilisation_name_and_colour_of_the_card(tmp_path: Path) -> None:
    scenario = built(tmp_path, "conquer", (Player("Inca", 1), Player("Maya", 2), Player("Varangians", 3)))
    players = [scenario.player_manager.players[n] for n in (1, 2, 3)]
    assert [p.civilization for p in players] == [Civilization.INCAS, Civilization.MAYANS, Civilization.VARANGIANS]
    assert [p.tribe_name for p in players] == ["Inca", "Maya", "Varangians"]
    assert [int(p.color) for p in players] == [0, 1, 2]
    assert [p.human for p in players] == [True, False, False]


def test_a_king_stands_on_free_ground_by_his_town_center() -> None:
    field = Battle(seed=3, mark=1, players=THREE, goal="king", kind="black-forest").field()
    others = {tile for t in field.things if t.kind is not Kind.KING for tile in t.tiles()}
    for king in (t for t in field.things if t.kind is Kind.KING):
        start = field.start(king.player)
        assert not set(king.tiles()) & others
        assert set(king.tiles()) <= reachable(field.size, field.blocked(), around(start))
        assert abs(king.x - start.x) + abs(king.y - start.y) < 20
