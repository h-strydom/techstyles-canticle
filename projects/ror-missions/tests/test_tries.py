import re
from pathlib import Path

import pytest

from ror_missions.board import script
from ror_missions.command import main
from ror_missions.tries import TRIES
from scenarios.library import Scenario, opened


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


@pytest.mark.parametrize("number", TRIES)
def test_every_number_on_the_screen_is_counted(number: int, tmp_path: Path) -> None:
    scenario = _made(number, tmp_path)
    names = {variable.name: variable.variable_id for variable in scenario.trigger_manager.variables}
    triggers = scenario.trigger_manager.triggers
    lines = "".join(each.short_description for each in triggers if each.display_on_screen)
    shown = {found.group(1) for found in re.finditer("<(.+?)>", lines)}
    changed = {effect.variable for each in triggers for effect in each.effects}
    assert shown == set(names)
    assert set(names.values()) <= changed


@pytest.mark.parametrize("number", TRIES)
def test_every_computer_player_has_a_script_of_ours(number: int, tmp_path: Path) -> None:
    scenario = _made(number, tmp_path)
    ours = {script("still"), script("town")}
    active = [player for player in scenario.player_manager.players[1:] if player.active]
    assert [player.human for player in active] == [True] + [False] * (len(active) - 1)
    assert {player.ai_script for player in active[1:]} <= ours


def test_a_count_looks_only_at_its_time(tmp_path: Path) -> None:
    triggers = {each.name: each for each in _made(1, tmp_path).trigger_manager.triggers}
    look, stop = triggers["arrived 1: look"], triggers["arrived 1: stop looking"]
    steps = [triggers[f"arrived 1: {amount}"] for amount in range(1, 11)]
    assert (look.conditions[0].timer, stop.conditions[0].timer) == (420, 422)
    assert not any(step.enabled for step in steps)
    ids = [step.trigger_id for step in steps]
    assert [effect.trigger_id for effect in look.effects] == ids
    assert [effect.trigger_id for effect in stop.effects] == ids
    assert [step.conditions[0].quantity for step in steps] == [step.effects[0].quantity for step in steps]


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
