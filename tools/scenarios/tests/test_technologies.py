from pathlib import Path

from scenarios.command import main
from scenarios.library import opened


def test_switches_technologies_off_and_on_again(base: Path, tmp_path: Path) -> None:
    target = tmp_path / "switched.aoe2scenario"
    arguments = ["switch", str(base), str(target), "--technology", "8", "--technology", "22", "--seconds", "30"]
    assert main(arguments) == 0
    off, on = opened(target).trigger_manager.triggers
    assert (off.name, on.name) == ("Off", "On")
    assert not off.conditions
    assert [condition.timer for condition in on.conditions] == [30]
    for trigger, enabled in ((off, 0), (on, 1)):
        found = [(effect.source_player, effect.technology, effect.enabled) for effect in trigger.effects]
        assert found == [(1, 8, enabled), (1, 22, enabled)]
