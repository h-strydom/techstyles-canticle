"""The window: the web view of the system, through pywebview. It passes on what the page asks."""

import html
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path
from typing import Protocol, cast, final

import webview

from crucible.page import PAGE
from crucible.session import Session


class Webview(Protocol):
    """The two calls of pywebview that we use. It has no types of its own."""

    def create_window(self, title: str, *, html: str, js_api: object, width: int, height: int) -> object:
        """Make the window."""
        ...

    def start(self) -> None:
        """Show it, and come back when it is closed."""
        ...


@final
class Bridge:
    """What the page can call. pywebview offers every public method, so the session stays private."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def play(self, short: bool) -> dict[str, object]:
        return asdict(self._session.play(short=short))

    def view(self) -> dict[str, object]:
        return asdict(self._session.view())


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


def show(profile: Path | None, load: Callable[[], Webview] = _pywebview) -> None:
    """Open the window, and wait until it is closed."""
    webview = load()
    _ = webview.create_window("Crucible", html=PAGE, js_api=Bridge(Session(profile)), width=640, height=480)
    webview.start()
