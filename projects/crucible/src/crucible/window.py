"""The window: the web view of the system, through pywebview. It passes on what the page asks."""

import html
from collections.abc import Callable, Sequence
from dataclasses import asdict
from pathlib import Path
from typing import Protocol, cast, final

import webview

import logbook
from crucible.door_log import logged
from crucible.page import PAGE
from crucible.saves import transfer
from crucible.screen.choose import choice
from crucible.screen.civs import Civs
from crucible.screen.desk import Desk
from crucible.screen.melee import Melee
from crucible.screen.values import Pretended
from crucible.session import Session

# The screens as `uv run pages` builds them. The packed file brings them along.
SCREENS = Path(__file__).parent / "dist" / "index.html"


class Window(Protocol):
    """What we use of a window of pywebview."""

    def create_file_dialog(
        self, dialog_type: int, *, save_filename: str = "", file_types: tuple[str, ...] = ()
    ) -> str | Sequence[str] | None:
        """Ask the player for a file."""
        ...

    def destroy(self) -> None:
        """Close the window."""
        ...


class Webview(Protocol):
    """The two calls of pywebview that we use. It has no types of its own."""

    def create_window(  # noqa: PLR0913 the names are pywebview's
        self, title: str, url: str | None = None, *, html: str | None = None, js_api: object, width: int, height: int
    ) -> "Window":
        """Make the window."""
        ...

    def start(self) -> None:
        """Show it, and come back when it is closed."""
        ...


@final
@logged
class Bridge:
    """What the first page can call. pywebview offers every public method, so the session stays private."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def play(self, short: bool) -> dict[str, object]:
        return asdict(self._session.play(short=short))

    def view(self) -> dict[str, object]:
        return asdict(self._session.view())


# `webview.FileDialog.OPEN` and `SAVE`.
OPEN_FILE, SAVE_FILE = 10, 30
FILE_TYPES = (f"Crucible save (*{transfer.ENDING})",)


def _chosen(found: str | Sequence[str] | None) -> Path | None:
    """Give the one file of a dialog, which some systems answer as a text and others as a list."""
    first = found if isinstance(found, str) else next(iter(found or ()), "")
    return Path(first) if first else None


@final
@logged
class Table:
    """What the screens can call. Their `door.ts` names the same."""

    def __init__(self, desk: Desk) -> None:
        self._desk = desk
        self._window: Window | None = None
        self._civs: tuple[Melee, Civs] | None = None

    def shown_in(self, window: Window) -> None:
        """Keep the window, for its file dialogs and to close it."""
        self._window = window

    def page_error(self, message: str, where: str, trace: str) -> None:
        logbook.fault("error in the page", message=message, where=where, trace=logbook.Whole(trace))

    def home(self) -> dict[str, object]:
        return asdict(self._desk.home())

    def civs(self) -> dict[str, object]:
        return asdict(choice())

    def new_game(self, civ: str) -> dict[str, object]:
        return asdict(self._desk.new_game(civ))

    def open(self, name: str) -> dict[str, object]:
        return asdict(self._desk.open(name))

    def rename(self, name: str, wanted: str) -> dict[str, object]:
        return asdict(self._desk.rename(name, wanted))

    def delete(self, name: str) -> dict[str, object]:
        return asdict(self._desk.delete(name))

    def export_text(self, name: str) -> dict[str, object]:
        return asdict(self._desk.export(name))

    def export_file(self, name: str) -> dict[str, object]:
        found = None
        if self._window:
            offered = self._desk.file_name(name)
            answer = self._window.create_file_dialog(SAVE_FILE, save_filename=offered, file_types=FILE_TYPES)
            found = _chosen(answer)
        return asdict(self._desk.export_to(name, found))

    def import_text(self, text: str) -> dict[str, object]:
        return asdict(self._desk.import_text(text))

    def import_file(self) -> dict[str, object]:
        found = None
        if self._window:
            found = _chosen(self._window.create_file_dialog(OPEN_FILE, file_types=(*FILE_TYPES, "All files (*.*)")))
        return asdict(self._desk.import_file(found))

    def exit(self) -> None:
        if self._window:
            self._window.destroy()

    def store(self) -> dict[str, object]:
        return asdict(self._desk.table().shop())

    def unlock(self, civ: str) -> dict[str, object]:
        return asdict(self._desk.table().unlock(civ))

    def glory_store(self) -> dict[str, object]:
        return asdict(self._desk.table().glory())

    def buy_upgrade(self, upgrade: str) -> dict[str, object]:
        return asdict(self._desk.table().buy(upgrade))

    def crown_shop(self) -> dict[str, object]:
        return asdict(self._desk.table().crowns())

    def buy_crown(self, upgrade: str) -> dict[str, object]:
        return asdict(self._desk.table().buy_crown(upgrade))

    def refund(self) -> dict[str, object]:
        return asdict(self._desk.table().refund())

    def _your(self) -> Civs:
        """Give Your Civs of the open save."""
        table = self._desk.table()
        if self._civs is None or self._civs[0] is not table:
            self._civs = (table, Civs(table))
        return self._civs[1]

    def opened(self, *names: str) -> dict[str, object]:
        return asdict(self._desk.table().opened(*names))

    def run_page(self) -> dict[str, object]:
        return asdict(self._desk.run().page())

    def run_difficulty(self, at: int) -> dict[str, object]:
        return asdict(self._desk.run().difficulty(at))

    def run_crown(self, action: str, choice: str) -> dict[str, object]:
        return asdict(self._desk.run().crown(action, choice))

    def run_pick(self, offer: int, place: int) -> dict[str, object]:
        return asdict(self._desk.run().pick(offer, place))

    def run_claim(self, place: int) -> dict[str, object]:
        return asdict(self._desk.run().claim(place))

    def run_play(self) -> dict[str, object]:
        return asdict(self._desk.play_run())

    def run_match(self) -> dict[str, object]:
        return asdict(self._desk.run().match())

    def run_seen(self) -> dict[str, object]:
        return asdict(self._desk.run().seen())

    def run_drop(self) -> dict[str, object]:
        return asdict(self._desk.run().drop())

    def run_again(self) -> dict[str, object]:
        return asdict(self._desk.run().again())

    def run_take_loss(self) -> dict[str, object]:
        return asdict(self._desk.run().take_loss())

    def run_pretend(self, outcome: Pretended) -> dict[str, object]:
        return asdict(self._desk.run().pretend(outcome))

    def screen(self) -> dict[str, object]:
        return asdict(self._desk.table().screen())

    def feats(self) -> dict[str, object]:
        return asdict(self._desk.feats())

    def claim(self, feat: str) -> dict[str, object]:
        return asdict(self._desk.claim(feat))

    def roll(self) -> dict[str, object]:
        return asdict(self._desk.table().roll())

    def back(self) -> dict[str, object]:
        return asdict(self._desk.table().back())

    def difficulty(self, at: int) -> dict[str, object]:
        return asdict(self._desk.table().difficulty(at))

    def levels(self, potential: int, chaos: int) -> dict[str, object]:
        return asdict(self._desk.table().levels(potential, chaos))

    def recalculate(self, wanted: str) -> dict[str, object]:
        return asdict(self._desk.table().recalculate(wanted))

    def play(self) -> dict[str, object]:
        return asdict(self._desk.play())

    def items(self) -> dict[str, object]:
        return asdict(self._desk.table().items())

    def wear(self, name: str) -> dict[str, object]:
        return asdict(self._desk.table().wear(name))

    def improve_item(self, name: str, seen: str) -> dict[str, object]:
        return asdict(self._desk.table().improve(name, seen))

    def history(self) -> dict[str, object]:
        return asdict(self._desk.table().history())

    def match(self) -> dict[str, object]:
        return asdict(self._desk.table().match())

    def seen(self) -> dict[str, object]:
        return asdict(self._desk.table().seen())

    def drop(self) -> dict[str, object]:
        return asdict(self._desk.table().drop())

    def again(self) -> dict[str, object]:
        return asdict(self._desk.table().again())

    def take_loss(self) -> dict[str, object]:
        return asdict(self._desk.table().take_loss())

    def pretend(self, outcome: Pretended) -> dict[str, object]:
        return asdict(self._desk.table().pretend(outcome))

    def play_as(self, civ: str) -> dict[str, object]:
        return asdict(self._desk.table().play_as(civ))

    def your_civs(self) -> dict[str, object]:
        return asdict(self._your().your_civs())

    def choose_civ(self, civ: str) -> dict[str, object]:
        return asdict(self._your().choose(civ))

    def options(self, place: str) -> dict[str, object]:
        return asdict(self._your().options(place))

    def swap(self, place: str, key: str) -> dict[str, object]:
        return asdict(self._your().swap(place, key))

    def twice(self, place: str) -> dict[str, object]:
        return asdict(self._your().twice(place))

    def lost_art(self, name: str) -> dict[str, object]:
        return asdict(self._your().lost_art(name))

    def set_age(self, place: str, age: str) -> dict[str, object]:
        return asdict(self._your().set_age(place, age))

    def set_version(self, place: str, version: str) -> dict[str, object]:
        return asdict(self._your().set_version(place, version))

    def improve(self, place: str) -> dict[str, object]:
        return asdict(self._your().improve(place))


def _typed(module: object) -> Webview:
    return cast("Webview", module)


def _pywebview() -> Webview:
    return _typed(webview)


def say(text: str, load: Callable[[], Webview] = _pywebview) -> None:
    """Show one message in a window of its own, and wait until it is closed."""
    logbook.fault("told the player", text=text)
    webview = load()
    page = '<!doctype html><meta charset="utf-8"><body style="background:#16181c;color:#e8e6e1;font:16px sans-serif">'
    _ = webview.create_window(
        "Crucible", html=page + f"<p>{html.escape(text)}</p>", js_api=object(), width=480, height=160
    )
    webview.start()


def show(desk: Desk, load: Callable[[], Webview] = _pywebview) -> None:
    """Open the window with the screens, and wait until it is closed."""
    webview = load()
    table = Table(desk)
    # pywebview serves a file of this computer by itself, on this computer only.
    table.shown_in(webview.create_window("Crucible", str(SCREENS), js_api=table, width=1600, height=900))
    webview.start()


def show_trial(profile: Path | None, load: Callable[[], Webview] = _pywebview) -> None:
    """Open the small first window, which tries the way to the game and back. It pays nothing."""
    webview = load()
    _ = webview.create_window("Crucible", html=PAGE, js_api=Bridge(Session(profile)), width=640, height=480)
    webview.start()
