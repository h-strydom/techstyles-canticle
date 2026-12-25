import re
from collections.abc import Callable
from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.board import ADD, RESOURCE, SET, SUBTRACT, Board, script
from ror_missions.command import main
from ror_missions.tries import TRIES
from scenarios.library import Scenario, Trigger, opened
from scenarios.rome import Seat


def _made(number: int, folder: Path) -> Scenario:
    assert main(["try", str(number), str(folder)]) == 0
    return opened(folder / f"canticle-try-{number}.aoe2scenario")


@pytest.mark.parametrize("number", TRIES)
def test_every_trigger_points_at_something_that_exists(number: int, tmp_path: Path) -> None:
    scenario = _made(number, tmp_path)
    triggers = scenario.trigger_manager.triggers
    known = {trigger.trigger_id for trigger in triggers}
    things = {unit.reference_id for units in scenario.unit_manager.units for unit in units}
    size = scenario.map_manager.map_size
    assert all(0 <= unit.x < size and 0 <= unit.y < size for units in scenario.unit_manager.units for unit in units)
    for trigger in triggers:
        assert trigger.conditions
        for condition in trigger.conditions:
            assert condition.unit_object in {None, -1} | things
        for effect in trigger.effects:
            assert effect.trigger_id in {None, -1} | known
            assert set(effect.selected_object_ids or []) <= things
            assert effect.location_object_reference in {None, -1} | things


def _after(triggers: list[Trigger], player: int, fired: Callable[[Trigger], bool]) -> int:
    """Return the number of a player after the triggers that fired."""
    number = 0
    effects = [effect for each in triggers if fired(each) for effect in each.effects]
    for effect in effects:
        if effect.effect_type == EffectId.MODIFY_RESOURCE and effect.source_player == player:
            assert effect.tribute_list == RESOURCE
            quantity = int(effect.quantity or 0)
            number = {SET: quantity, ADD: number + quantity, SUBTRACT: number - quantity}[effect.operation or 0]
    return number


@pytest.mark.parametrize("number", TRIES)
def test_the_screen_shows_each_reading_as_a_digit(number: int, tmp_path: Path) -> None:
    triggers = _made(number, tmp_path).trigger_manager.triggers
    lines = [each.short_description for each in triggers if each.display_on_screen]
    assert lines
    for line in lines:
        shown = re.fullmatch(r"<Relics Captured, (\d)> = 1, (.+), 0", line)
        assert shown
        player, names = int(shown[1]), str(shown[2]).split(", ")
        assert _after(triggers, player, lambda each: "nothing measured" in each.name) == 1_999_990
        nothing = _after(triggers, player, lambda each: "nothing measured" in each.name or each.name.endswith(": look"))
        assert str(nothing) == "1" + "0" * len(names) + "9" * (5 - len(names)) + "0"
        for place, name in enumerate(names, start=1):
            steps = [each for each in triggers if re.fullmatch(re.escape(name) + r": \d", each.name)]
            assert 1 <= len(steps) <= 8
            assert not any(step.enabled for step in steps)
            one = _after(triggers, player, lambda each, steps=steps: "nothing" in each.name or each in steps[:1])
            assert one == 1_999_990 + 10 ** (6 - place)
            look = [each for each in triggers if each.name == f"{name}: look"]
            whole = _after(triggers, player, lambda each, used=(*look, *steps): "nothing" in each.name or each in used)
            assert str(whole)[place] == str(len(steps))


def test_a_number_has_room_for_five_readings() -> None:
    with pytest.raises(ValueError, match="not 6"):
        Board(20, [Seat("You", "GREEK-CIV", human=True)]).show(1, *"abcdef")


@pytest.mark.parametrize("number", TRIES)
def test_every_computer_player_has_a_script_of_ours(number: int, tmp_path: Path) -> None:
    scenario = _made(number, tmp_path)
    ours = {script("still"), script("town")}
    active = [player for player in scenario.player_manager.players[1:] if player.active]
    assert [player.human for player in active] == [True] + [False] * (len(active) - 1)
    assert {player.ai_script for player in active[1:]} <= ours


def test_a_count_looks_only_at_its_time(tmp_path: Path) -> None:
    triggers = {each.name: each for each in _made(1, tmp_path).trigger_manager.triggers}
    look, stop = triggers["there 7:00: look"], triggers["there 7:00: stop looking"]
    steps = [triggers[f"there 7:00: {amount}"] for amount in range(1, 9)]
    assert (look.conditions[0].timer, stop.conditions[0].timer) == (420, 422)
    ids = [step.trigger_id for step in steps]
    assert [effect.trigger_id for effect in look.effects if effect.effect_type == EffectId.ACTIVATE_TRIGGER] == ids
    assert [effect.trigger_id for effect in stop.effects] == ids
    assert [step.conditions[0].quantity for step in steps] == list(range(1, 9))


@pytest.mark.parametrize("name", ["still", "town"])
def test_a_script_has_whole_rules_and_never_attacks(name: str) -> None:
    code = re.sub(";.*", "", script(name))
    assert code.count("(") == code.count(")")
    assert code.count("(defrule") == code.count("=>")
    assert "sn-number-attack-groups 0" in code
    assert "attack-now" not in code


def test_never_writes_over_a_map(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = tmp_path / "canticle-try-5.aoe2scenario"
    _ = target.write_bytes(b"kept")
    assert main(["try", "5", str(tmp_path)]) == 2
    assert target.name in capsys.readouterr().err
    assert target.read_bytes() == b"kept"
