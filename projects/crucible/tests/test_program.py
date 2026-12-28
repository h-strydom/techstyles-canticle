import sys
from collections.abc import Sequence
from pathlib import Path
from typing import final

import pytest

from crucible import __main__, pack, window
from crucible.page import PAGE
from crucible.session import Session


@final
class FakeWebview:
    def __init__(self) -> None:
        self.bridge: window.Bridge | None = None
        self.started = False

    def create_window(self, title: str, *, html: str, js_api: object, width: int, height: int) -> object:
        assert (title, html, width, height) == ("Crucible", PAGE, 640, 480)
        assert isinstance(js_api, window.Bridge)
        self.bridge = js_api
        return object()

    def start(self) -> None:
        self.started = True


def test_the_window_shows_the_page_and_passes_on_what_it_asks(tmp_path: Path) -> None:
    webview = FakeWebview()
    window.show(tmp_path, load=lambda: webview)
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
        def create_window(self, title: str, *, html: str, js_api: object, width: int, height: int) -> object:
            assert (title, width, height) == ("Crucible", 480, 160)
            pages.append(html)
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
    opened: list[Path | None] = []
    monkeypatch.setattr(window, "show", opened.append)
    assert __main__.main(["--profile", "somewhere"]) == 0
    assert opened == [Path("somewhere")]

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
    assert "--onefile" in calls[0]
    assert Path(calls[0][-1]).is_file()
    assert [call[1:] for call in calls[1:]] == [["--self-test"], ["--self-test"]]
    assert "SHA-256" in capsys.readouterr().out


@pytest.mark.parametrize(("codes", "expected"), [([1], 1), ([0, 1], 1)])
def test_packing_stops_at_the_first_failure(tmp_path: Path, codes: list[int], expected: int) -> None:
    left = iter(codes)
    assert pack.main(lambda _command: next(left), tmp_path) == expected


def test_packing_outside_the_repository_is_refused(tmp_path: Path) -> None:
    assert pack.main(folder=tmp_path / "nowhere") == 2
    assert pack._run([sys.executable, "-c", "raise SystemExit(3)"]) == 3  # pyright: ignore[reportPrivateUsage] the one call that runs a real program
