"""What must not happen when a runner is stopped at a bad moment, runs twice, or meets something unknown."""

import errno
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest
from game_table import Table
from invented_game import SEED, Course

from matches.lobby import UnknownScreenError
from matches.store import StoreError

type MakeTable = Callable[..., Table]
CLICKS_BEFORE_THE_MATCH = 21


def stop_once(one: Table, method: str, when: Callable[..., bool]) -> None:
    """Let somebody press Ctrl+C in the first call of a method for which `when` says so."""
    real = cast("Callable[..., object]", getattr(one.game, method))
    stopped: list[bool] = []

    def call(*arguments: object) -> object:
        if not stopped and when(*arguments):
            stopped.append(True)
            raise KeyboardInterrupt
        return real(*arguments)

    setattr(one.game, method, call)


@pytest.mark.parametrize(
    ("method", "screen"),
    [("click", "ended"), ("get", "statistics"), ("names", "statistics")],
)
def test_a_store_that_was_interrupted_goes_on(table: MakeTable, method: str, screen: str):
    one = table(Course(winner=2), Course(winner=1))
    stop_once(one, method, lambda *_: one.game.screen == screen)
    with pytest.raises(KeyboardInterrupt):
        _ = one.run()
    assert one.run()
    (line,) = one.lines
    assert (line["result"], line["seed"]) == (2, SEED)
    assert line["sources"] == {"script": 2, "recording": 2, "page": 2}


def test_a_full_disk_leaves_no_half_file(table: MakeTable, monkeypatch: pytest.MonkeyPatch):
    one = table(Course(), Course())
    real, failed = Path.write_bytes, list[Path]()

    def write(path: Path, content: bytes) -> int:
        if not failed and content == one.game.files.get("profile/canticle-match.xsdat"):
            failed.append(path)
            _ = real(path, content[: len(content) // 2])
            raise OSError(errno.ENOSPC, "No space left")
        return real(path, content)

    monkeypatch.setattr(Path, "write_bytes", write)
    with pytest.raises(OSError, match="No space"):
        _ = one.run()
    assert one.run()
    (line,) = one.lines
    assert (line["result"], line["seconds"]) == (1, 200)
    folder = one.store.folder / "EXP-20260101-01-test/batch-001"
    assert (folder / "batch-001-state.xsdat").read_bytes() == one.game.files["profile/canticle-match.xsdat"]
    assert len(list(folder.iterdir())) == 4


def test_a_line_that_is_cut_off_is_written_again(table: MakeTable):
    one = table(Course(winner=1), Course(winner=2), matches=2)
    stop_once(one, "build", lambda: len(one.lines) == 1)
    with pytest.raises(KeyboardInterrupt):
        _ = one.run()
    (file,) = one.path.parent.glob("matches-*.jsonl")
    whole = file.read_text(encoding="utf-8")
    assert whole.count("\n") == 1
    _ = file.write_text(whole + whole[: len(whole) // 2], encoding="utf-8")
    assert one.run()
    assert [line["result"] for line in one.lines] == [1, 2]
    assert file.read_text(encoding="utf-8").startswith(whole)


@pytest.mark.parametrize("clicks", range(CLICKS_BEFORE_THE_MATCH))
def test_nothing_is_clicked_or_typed_on_something_unknown(table: MakeTable, clicks: int):
    one = table(Course())
    one.game.offer_after = clicks
    with pytest.raises(UnknownScreenError):
        _ = one.run()
    assert len(one.game.clicks) == clicks


def test_that_is_every_click_before_the_match(table: MakeTable):
    one = table(Course())
    assert one.run()
    assert one.game.clicks.index("start") == CLICKS_BEFORE_THE_MATCH - 1


def test_the_speed_key_is_not_pressed_on_something_unknown(table: MakeTable):
    one = table(Course())
    keys: list[str] = []

    def press(name: str) -> None:
        keys.append(name)
        one.game.screen, one.game.courses = "an offer", []

    one.game.key = press
    with pytest.raises(UnknownScreenError):
        _ = one.run()
    assert keys == ["j"]


def test_another_broken_line_is_not_thrown_away(table: MakeTable):
    one = table(Course())
    file = one.path.parent / "matches-20260101.jsonl"
    _ = file.write_text('{"half": \n{}\n', encoding="utf-8")
    with pytest.raises(StoreError, match="Line 1"):
        _ = one.run()
