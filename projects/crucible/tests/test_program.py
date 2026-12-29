import json
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import final

import pytest
from melee_battles import POOL_FILE

from crucible import __main__, pack, window
from crucible.page import PAGE
from crucible.screen import start
from crucible.session import Session


@final
class FakeWebview:
    def __init__(self) -> None:
        self.bridge: window.Bridge | None = None
        self.started = False
        self.shown: str | None = None
        self.api: object = None

    def create_window(  # noqa: PLR0913 the names are pywebview's
        self, title: str, url: str | None = None, *, html: str | None = None, js_api: object, width: int, height: int
    ) -> object:
        assert title == "Crucible"
        assert min(width, height) > 0
        self.shown = url or html
        if isinstance(js_api, window.Bridge):
            self.bridge = js_api
        self.api = js_api
        return object()

    def start(self) -> None:
        self.started = True


def test_the_window_shows_the_screens(tmp_path: Path) -> None:
    webview = FakeWebview()
    window.show(start.melee(None, tmp_path), load=lambda: webview)
    assert webview.started
    assert webview.shown == str(window.SCREENS)
    assert isinstance(webview.api, window.Table)


def test_the_trial_window_shows_the_page_and_passes_on_what_it_asks(tmp_path: Path) -> None:
    webview = FakeWebview()
    window.show_trial(tmp_path, load=lambda: webview)
    assert webview.started
    assert webview.bridge is not None
    assert webview.bridge.view()["outcome"] == "ready"
    assert "resources/_common/scenario" in str(webview.bridge.play(short=True)["error"])


def test_the_page_names_each_thing_that_the_session_can_say() -> None:
    for outcome in ("ready", "not seen", "playing", "won", "lost", "no winner"):
        assert f'"{outcome}":' in PAGE


def test_a_message_has_a_window_of_its_own() -> None:
    pages: list[str] = []

    @final
    class Saying:
        def create_window(  # noqa: PLR0913 the names are pywebview's
            self,
            title: str,
            url: str | None = None,
            *,
            html: str | None = None,
            js_api: object,
            width: int,
            height: int,
        ) -> object:
            assert (title, url, width, height) == ("Crucible", None, 480, 160)
            pages.append(str(html))
            return js_api

        def start(self) -> None:
            pages.append("shown")

    window.say("<open already>", load=Saying)
    assert "&lt;open already&gt;" in pages[0]
    assert pages[1] == "shown"


def test_the_window_library_is_pywebview() -> None:
    assert callable(window._pywebview().create_window)  # pyright: ignore[reportPrivateUsage] no window is opened


def test_the_command_opens_the_window_or_tries_itself(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    opened: list[object] = []
    monkeypatch.setattr(window, "show", opened.append)
    monkeypatch.setattr(window, "show_trial", opened.append)
    monkeypatch.setattr(__main__, "build_screens", lambda: True)
    assert __main__.main(["--trial", "--profile", "somewhere"]) == 0
    assert opened == [Path("somewhere")]
    assert __main__.main([]) == 0
    assert len(opened) == 2

    assert __main__.main(["--self-test"]) == 0

    def broken(_session: Session, *, short: bool = False) -> object:
        raise OSError(short)

    monkeypatch.setattr(Session, "play", broken)
    with pytest.raises(OSError, match="False"):
        _ = __main__.self_test()


def test_the_self_test_fails_when_no_scenario_was_written(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Session, "play", Session.view)
    assert __main__.self_test() == 1


def test_packing_runs_pyinstaller_and_then_the_packed_file_twice(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    calls: list[list[str]] = []

    def run(command: Sequence[str]) -> int:
        calls.append(list(command))
        if "PyInstaller" in command:
            (tmp_path / "dist").mkdir()
            for name in ("Crucible", "Crucible.exe"):
                _ = (tmp_path / "dist" / name).write_bytes(b"packed")
        return 0

    assert pack.main(run, tmp_path) == 0
    assert calls[0][-1] == "pages"  # the screens first, so that the file holds them
    assert "--onefile" in calls[1]
    assert Path(calls[1][-1]).is_file()
    assert [call[1:] for call in calls[2:]] == [["--self-test"], ["--self-test"]]
    assert "SHA-256" in capsys.readouterr().out


@pytest.mark.parametrize(("codes", "expected"), [([1], 1), ([0, 1], 1), ([0, 0, 1], 1)])
def test_packing_stops_at_the_first_failure(tmp_path: Path, codes: list[int], expected: int) -> None:
    left = iter(codes)
    assert pack.main(lambda _command: next(left), tmp_path) == expected


def test_packing_outside_the_repository_is_refused(tmp_path: Path) -> None:
    assert pack.main(folder=tmp_path / "nowhere") == 2
    assert pack._run([sys.executable, "-c", "raise SystemExit(3)"]) == 3  # pyright: ignore[reportPrivateUsage] the one call that runs a real program


@pytest.mark.parametrize(("built", "arguments"), [(False, []), (True, ["--sample", "no such file"])])
def test_what_cannot_be_opened_is_said(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, built: bool, arguments: list[str]
) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr(__main__, "build_screens", lambda: built)
    said: list[str] = []
    monkeypatch.setattr(window, "say", said.append)
    monkeypatch.setattr(window, "show", said.append)
    assert __main__.main(arguments) == 2
    assert len(said) == 1


def test_the_screens_are_built_from_source_and_brought_by_the_packed_file(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[list[str]] = []

    def run(command: list[str], **_: object) -> subprocess.CompletedProcess[bytes]:
        calls.append(command)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(subprocess, "run", run)
    assert __main__.build_screens()
    monkeypatch.setattr(__main__, "packed", lambda: True)
    assert __main__.build_screens()
    assert len(calls) == 1
    monkeypatch.setattr(window, "SCREENS", Path("not there"))
    assert __main__.self_test() == 1


def test_the_window_passes_on_each_call(tmp_path: Path) -> None:
    calls = window.Table(start.melee(None, tmp_path, POOL_FILE))
    answers = [calls.screen(), calls.roll(), calls.difficulty(1), calls.back()]
    answers += [calls.play(), calls.match(), calls.pretend("won")]
    assert all(json.dumps(each) for each in answers)
