"""The window: the web view of the system, through pywebview. It passes on what the page asks."""

import html
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path
from typing import Protocol, cast, final

import webview

from crucible.page import PAGE
from crucible.screen.civs import Civs
from crucible.screen.melee import Melee
from crucible.screen.values import Pretended
from crucible.session import Session

# The screens as `uv run pages` builds them. The packed file brings them along.
SCREENS = Path(__file__).parent / "dist" / "index.html"


class Webview(Protocol):
    """The two calls of pywebview that we use. It has no types of its own."""

    def create_window(  # noqa: PLR0913 the names are pywebview's
        self, title: str, url: str | None = None, *, html: str | None = None, js_api: object, width: int, height: int
    ) -> object:
        """Make the window."""
        ...

    def start(self) -> None:
        """Show it, and come back when it is closed."""
        ...


@final
class Bridge:
    """What the first page can call. pywebview offers every public method, so the session stays private."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def play(self, short: bool) -> dict[str, object]:
        return asdict(self._session.play(short=short))

    def view(self) -> dict[str, object]:
        return asdict(self._session.view())


@final
class Table:
    """What the screens can call. Their `door.ts` names the same."""

    def __init__(self, melee: Melee) -> None:
        self._melee = melee
        self._civs = Civs(melee)

    def screen(self) -> dict[str, object]:
        return asdict(self._melee.screen())

    def roll(self) -> dict[str, object]:
        return asdict(self._melee.roll())

    def back(self) -> dict[str, object]:
        return asdict(self._melee.back())

    def difficulty(self, at: int) -> dict[str, object]:
        return asdict(self._melee.difficulty(at))

    def play(self) -> dict[str, object]:
        return asdict(self._melee.play())

    def match(self) -> dict[str, object]:
        return asdict(self._melee.match())

    def seen(self) -> dict[str, object]:
        return asdict(self._melee.seen())

    def drop(self) -> dict[str, object]:
        return asdict(self._melee.drop())

    def again(self) -> dict[str, object]:
        return asdict(self._melee.again())

    def take_loss(self) -> dict[str, object]:
        return asdict(self._melee.take_loss())

    def pretend(self, outcome: Pretended) -> dict[str, object]:
        return asdict(self._melee.pretend(outcome))

    def your_civs(self) -> dict[str, object]:
        return asdict(self._civs.your_civs())

    def choose_civ(self, civ: str) -> dict[str, object]:
        return asdict(self._civs.choose(civ))

    def options(self, place: str) -> dict[str, object]:
        return asdict(self._civs.options(place))

    def swap(self, place: str, key: str) -> dict[str, object]:
        return asdict(self._civs.swap(place, key))

    def set_age(self, place: str, age: str) -> dict[str, object]:
        return asdict(self._civs.set_age(place, age))

    def improve(self, place: str) -> dict[str, object]:
        return asdict(self._civs.improve(place))


def _typed(module: object) -> Webview:
    return cast("Webview", module)


def _pywebview() -> Webview:
    return _typed(webview)


def say(text: str, load: Callable[[], Webview] = _pywebview) -> None:
    """Show one message in a window of its own, and wait until it is closed."""
    webview = load()
    page = '<!doctype html><meta charset="utf-8"><body style="background:#16181c;color:#e8e6e1;font:16px sans-serif">'
    _ = webview.create_window(
        "Crucible", html=page + f"<p>{html.escape(text)}</p>", js_api=object(), width=480, height=160
    )
    webview.start()


def show(melee: Melee, load: Callable[[], Webview] = _pywebview) -> None:
    """Open the window with the screens, and wait until it is closed."""
    webview = load()
    # pywebview serves a file of this computer by itself, on this computer only.
    _ = webview.create_window("Crucible", str(SCREENS), js_api=Table(melee), width=1600, height=900)
    webview.start()


def show_trial(profile: Path | None, load: Callable[[], Webview] = _pywebview) -> None:
    """Open the small first window, which tries the way to the game and back. It pays nothing."""
    webview = load()
    _ = webview.create_window("Crucible", html=PAGE, js_api=Bridge(Session(profile)), width=640, height=480)
    webview.start()
