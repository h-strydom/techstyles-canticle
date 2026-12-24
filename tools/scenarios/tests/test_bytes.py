"""Files that hold the same values with other bytes are different files."""

import io
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from scenarios import differences
from scenarios.command import main
from scenarios.library import opened, saved, stored_in

HINTS = "Messages.ascii_hints"
type Repack = Callable[..., Path]


@pytest.fixture(scope="module")
def filled(base: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    scenario = opened(base)
    scenario.message_manager.hints = "hello é"
    scenario.player_manager.players[1].tribe_name = "Invented"
    path = tmp_path_factory.mktemp("filled") / "filled.aoe2scenario"
    saved(scenario, path)
    return path


@pytest.mark.parametrize(
    "change",
    [
        pytest.param(("\x08\0hello é".encode(), "\x09\0hello é\0".encode(), HINTS), id="a zero at the end"),
        pytest.param(("\x08\0hello é".encode(), "\x07\0hello é".encode("latin-1"), HINTS), id="another encoding"),
        pytest.param((b"Invented\0\0", b"Invented\0X", "DataHeader.tribe_names[0]"), id="after the first zero"),
    ],
)
def test_reports_the_place_of_other_bytes(
    filled: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    with_other_bytes: Repack,
    change: tuple[bytes, bytes, str],
) -> None:
    old, new, place = change
    changed = with_other_bytes(filled, tmp_path / "changed.aoe2scenario", old, new)
    _, found = differences.between_files(filled, changed)
    assert [each.place for each in found] == [place]
    assert found[0].first != found[0].second
    assert main(["compare", str(filled), str(changed)]) == 1
    assert "same value, other bytes" in capsys.readouterr().out


def test_reports_bytes_after_the_content(
    filled: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str], with_other_bytes: Repack
) -> None:
    inside = with_other_bytes(filled, tmp_path / "inside.aoe2scenario", b"", b"INVENTED")
    behind = with_other_bytes(filled, tmp_path / "behind.aoe2scenario", b"", b"", b"INVENTED")
    for changed in (inside, behind):
        assert main(["compare", str(filled), str(changed)]) == 1
        assert "INVENTED" not in capsys.readouterr().out
    other = with_other_bytes(filled, tmp_path / "other.aoe2scenario", b"", b"", b"inventeD")
    assert main(["compare", str(behind), str(other)]) == 1


def test_packing_the_same_content_again_is_no_difference(
    filled: Path, tmp_path: Path, with_other_bytes: Repack
) -> None:
    again = with_other_bytes(filled, tmp_path / "again.aoe2scenario", b"", b"")
    assert main(["compare", str(filled), str(again)]) == 0


def test_the_whole_content_is_compared_too(base: Path) -> None:
    stored = stored_in(base)
    other = type(stored)(stored.version, stored.sections, stored.tree, stored.content + b"!")
    assert [each.place for each in differences.between_stored(stored, other)] == ["(the whole content)"]


def test_other_bytes_of_an_ai_are_never_shown(
    base: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str], with_other_bytes: Repack
) -> None:
    scenario = opened(base)
    scenario.player_manager.players[1].ai_script = "SECRETTEXT"
    source = tmp_path / "ai.aoe2scenario"
    saved(scenario, source)
    changed = with_other_bytes(
        source, tmp_path / "other.aoe2scenario", b"\x0a\0\0\0SECRETTEXT", b"\x0b\0\0\0SECRETTEXT\0"
    )
    assert main(["compare", str(source), str(changed)]) == 1
    printed = capsys.readouterr().out
    assert "PlayerDataTwo.ai_files: (hidden) -> (hidden, differs)" in printed
    assert "SECRET" not in printed
    assert "53 45 43" not in printed


def test_prints_on_an_output_that_knows_few_letters(filled: Path, base: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    scenario = opened(filled)
    scenario.message_manager.hints = "hello 日本"
    other = base.with_name("letters.aoe2scenario")
    saved(scenario, other)
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(io.BytesIO(), encoding="cp1252"))
    assert main(["compare", str(filled), str(other)]) == 1


@pytest.mark.parametrize("content", [None, b"", b"no scenario at all", b"1.59\x04\0\0\0abcd", "half"])
def test_a_file_that_cannot_be_read_gives_exit_code_2(
    base: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str], content: bytes | str | None
) -> None:
    wrong = tmp_path / "wrong.aoe2scenario"
    if content is not None:
        whole = base.read_bytes()
        _ = wrong.write_bytes(content if isinstance(content, bytes) else whole[: len(whole) // 2])
    assert main(["compare", str(base), str(wrong)]) == 2
    assert main(["switch", str(wrong), str(tmp_path / "target"), "--technology", "8"]) == 2
    assert "wrong.aoe2scenario" in capsys.readouterr().err
