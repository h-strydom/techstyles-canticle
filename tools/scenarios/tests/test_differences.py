from pathlib import Path

import pytest

from scenarios.command import main
from scenarios.differences import MISSING, Difference, between, between_files
from scenarios.library import new_trigger, opened, saved

EFFECT = "Triggers.trigger_data[0].effect_data[0]"
# These follow from saving a file, not from what was changed in it.
OF_SAVING = {"DataHeader.filename", "FileHeader.timestamp_of_last_save"}


def _with_loom(base: Path, target: Path, enabled: int) -> Path:
    scenario = opened(base)
    _ = new_trigger(scenario, "Loom").new_effect.enable_disable_technology(
        source_player=1, technology=22, enabled=enabled
    )
    saved(scenario, target)
    return target


def test_finds_the_one_field_that_differs(base: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    first = _with_loom(base, tmp_path / "off.aoe2scenario", 0)
    second = _with_loom(base, tmp_path / "on.aoe2scenario", 1)
    versions, found = between_files(first, second)
    assert versions[0] == versions[1]
    assert [each for each in found if each.place not in OF_SAVING] == [Difference(f"{EFFECT}.enabled", "0", "1")]
    assert main(["compare", str(first), str(second)]) == 1
    assert f"{EFFECT}.enabled: 0 -> 1" in capsys.readouterr().out


def test_equal_files_have_no_differences(base: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # The effect holds a "not a number", which does not equal itself.
    path = _with_loom(base, tmp_path / "same.aoe2scenario", 1)
    assert main(["compare", str(path), str(path)]) == 0
    assert capsys.readouterr().out == "0 differences\n"


def test_the_text_of_an_ai_is_never_shown(base: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    scenario = opened(base)
    scenario.player_manager.players[1].ai_script = "INVENTED"
    changed = tmp_path / "ai.aoe2scenario"
    saved(scenario, changed)
    assert main(["compare", str(base), str(changed)]) == 1
    printed = capsys.readouterr().out
    assert "PlayerDataTwo.ai_files: (hidden) -> (hidden, differs)" in printed
    assert "INVENTED" not in printed


def test_shows_fields_and_items_that_only_one_file_has() -> None:
    long = "x" * 100
    found = list(between({"a": 1, "b": [1]}, {"b": [1, {"c": 2}], "d": long}, "S"))
    assert found == [
        Difference("S.a", "1", "(not there)"),
        Difference("S.b (length)", "1", "2"),
        Difference("S.b[1]", "(not there)", "(a whole structure)"),
        Difference("S.d", "(not there)", f"{repr(long)[:57]}..."),
    ]
    assert list(between(MISSING, MISSING, "S")) == []


def test_says_that_versions_differ_and_cuts_long_lists(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def three(_first: Path, _second: Path) -> tuple[tuple[str, str], list[Difference]]:
        return ("1.58", "1.59"), [Difference(f"Map.{name}", "0", "1") for name in "abc"]

    monkeypatch.setattr("scenarios.differences.between_files", three)
    assert main(["compare", "one", "two", "--limit", "1"]) == 1
    assert capsys.readouterr().out.splitlines() == [
        "The versions differ: 1.58 and 1.59",
        "Map.a: 0 -> 1",
        "Map: 2 more",
        "3 differences",
    ]
