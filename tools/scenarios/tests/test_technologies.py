from pathlib import Path

import pytest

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


def test_never_writes_over_a_file(base: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    before = base.read_bytes()
    existing = tmp_path / "existing.aoe2scenario"
    _ = existing.write_bytes(b"kept")
    same = base.parent / "." / ".." / base.parent.name / base.name
    for target in (base, same, existing):
        assert main(["switch", str(base), str(target), "--technology", "8"]) == 2
        assert target.name in capsys.readouterr().err
    assert (base.read_bytes(), existing.read_bytes()) == (before, b"kept")
