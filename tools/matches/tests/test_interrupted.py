"""What must not happen when a runner is stopped at a bad moment, runs twice, or meets something unknown."""

import errno
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest
from game_table import Table
from invented_game import SEED, Course
from PIL import Image

from matches import batch
from matches.game import NoWindowError
from matches.lobby import UnknownScreenError
from matches.recording import RecordingError
from matches.state import StateError
from matches.store import Store, StoreError, add_line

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


@pytest.mark.parametrize("screen", ["menu", "ended"])
def test_a_runner_stopped_before_the_speed_keys_goes_on_when_the_match_is_over(table: MakeTable, screen: str):
    one = table(Course(ends=100, winner=2), Course(winner=1))
    stop_once(one, "get", lambda *_: one.game.screen == "match")
    with pytest.raises(KeyboardInterrupt):
        _ = one.run()
    if screen == "menu":
        one.game.start()  # Somebody closed the match.
    else:
        one.game.wait(100)  # The match ends while nobody looks.
    assert one.run()
    assert [line["ended"] for line in one.lines] == (["left", "win"] if screen == "menu" else ["win"])


@pytest.mark.parametrize("what", ["profile/canticle-match.xsdat", "recording"])
def test_a_file_in_a_new_form_ends_the_match_and_is_kept(table: MakeTable, what: str):
    """An update of the game can change both files. The next call must not stumble over the same match again."""
    one = table(Course(), Course())
    get = one.game.get

    def changed(path: str) -> bytes | None:
        content = get(path)
        if content and (path == what or (what == "recording" and path.endswith(".aoe2record"))):
            return content[:4] + b"\x01" * 60 + content[64:] if what == "recording" else b"\x07" + content[1:]
        return content

    one.game.get = changed
    with pytest.raises((StateError, RecordingError)):
        _ = one.run()
    (line,) = one.lines
    assert (line["result"], line["ended"]) == ("void", "unreadable")
    assert any(name.endswith(("state.xsdat", "match.aoe2record")) for name in cast("dict[str, str]", line["files"]))
    one.game.get = get
    one.game.start()
    assert one.run()
    assert [line["result"] for line in one.lines] == ["void", 1]


def test_a_win_that_two_files_confirm_stays_one_when_the_window_dies(table: MakeTable):
    one = table(Course(winner=2))
    click = one.game.click

    def die(x: int, y: int) -> None:
        if one.game.screen == "ended":
            one.game.screen = "no window"
            raise NoWindowError("no window")
        click(x, y)

    one.game.click = die
    assert one.run()
    (line,) = one.lines
    assert (line["result"], line["ended"]) == (2, "win")
    assert line["sources"] == {"script": 2, "recording": 2, "page": None}
    assert "no window" in str(line["notes"])


def test_notes_made_while_storing_survive_a_stop(table: MakeTable, monkeypatch: pytest.MonkeyPatch):
    one = table(Course())
    get = one.game.get

    def without_its_end(path: str) -> bytes | None:
        content = get(path)
        return content[:-11] if content and path.endswith(".aoe2record") else content

    one.game.get = without_its_end
    stopped = list[bool]()

    def stop(*arguments: object) -> object:
        if not stopped:
            stopped.append(True)
            raise KeyboardInterrupt
        return cast("Callable[..., object]", add_line)(*arguments)

    monkeypatch.setattr(batch, "add_line", stop)
    with pytest.raises(KeyboardInterrupt):
        _ = one.run()
    assert one.run()
    assert cast("list[str]", one.lines[0]["notes"]).count("The recording has no end.") == 1


def test_a_lock_that_cannot_be_opened_says_so(tmp_path: Path):
    (tmp_path / "lock.db").mkdir()
    with pytest.raises(StoreError, match="lock"), Store(tmp_path).alone():
        pass


def test_sparks_over_a_button_do_not_stop_the_batch(table: MakeTable):
    """They fly over the last page, and hide for a moment what the runner knows it by."""
    one = table(Course())
    picture, looks = one.game.picture, [0]

    def with_sparks() -> Image.Image:
        if one.game.screen != "ended":
            return picture()
        looks[0] += 1
        one.game.screen = "sparks" if looks[0] in (4, 5) else "ended"
        try:
            return picture()
        finally:
            one.game.screen = "ended"

    one.game.picture = with_sparks
    assert one.run()
    assert one.lines[0]["ended"] == "win"


@pytest.mark.parametrize("page", ["ended", "statistics"])
def test_a_page_that_stays_after_the_clicks_leads_to_a_restart(table: MakeTable, page: str):
    """The game froze like that once. The match before it is over, and its files are there."""
    one = table(Course(winner=2), Course(), matches=2)
    one.game.stuck = page
    assert one.run()
    assert [line["result"] for line in one.lines] == [2, 1]
    assert one.game.starts == 1
    assert all(line["files"] for line in one.lines)
