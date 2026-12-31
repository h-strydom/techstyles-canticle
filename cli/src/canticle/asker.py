"""The two questions of the menu, on prompt_toolkit. Esc and q go back, Ctrl+C raises KeyboardInterrupt."""

import os
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol, cast

import questionary
from prompt_toolkit.input import Input
from prompt_toolkit.key_binding import KeyBindings, KeyPressEvent, merge_key_bindings
from prompt_toolkit.keys import Keys
from prompt_toolkit.output import ColorDepth, Output
from prompt_toolkit.output.defaults import create_output
from prompt_toolkit.styles import Style
from questionary.prompts.common import InquirerControl

import logbook

# One colour, for what is chosen. All else is plain.
STYLE = Style(
    [
        ("qmark", "noinherit"),
        ("question", "bold"),
        ("pointer", "bold"),
        ("highlighted", "bold noinherit"),
        ("selected", "fg:ansicyan noinherit"),
        ("answer", "fg:ansicyan"),
        ("instruction", "noinherit"),
    ]
)


@dataclass(frozen=True)
class Choice:
    value: str
    label: str
    checked: bool = False


class Asker(Protocol):
    def one(self, title: str, choices: Sequence[Choice]) -> str | None:
        """Return the chosen value, or None to go back."""
        ...

    def several(self, title: str, choices: Sequence[Choice]) -> list[str] | None:
        """Return the ticked values, or None to go back."""
        ...


def _go_back(event: KeyPressEvent) -> None:
    event.app.exit(result=None)


def _take_the_marked(question: questionary.Question, keys: KeyBindings) -> None:
    """Let Enter with nothing ticked take the marked line. Else it looks done, and nothing happens."""
    (lines,) = (each for each in question.application.layout.find_all_controls() if isinstance(each, InquirerControl))

    def enter(event: KeyPressEvent) -> None:
        ticked = [str(each.value) for each in lines.get_selected_values()]
        if not ticked:
            lines.selected_options = [cast("object", lines.get_pointed_at().value)]
            ticked = [str(each.value) for each in lines.get_selected_values()]
        lines.is_answered = True
        event.app.exit(result=ticked)

    _ = keys.add(Keys.ControlM, eager=True)(enter)


def _with_back(question: questionary.Question, keys: KeyBindings | None = None) -> object:
    keys = keys or KeyBindings()
    for key in (Keys.Escape, "q"):
        _ = keys.add(key, eager=True)(_go_back)
    application = question.application
    application.key_bindings = merge_key_bindings([*filter(None, [application.key_bindings]), keys])
    return cast("object", question.unsafe_ask())


@dataclass(frozen=True)
class Terminal:
    """Asks in the terminal. A test gives an input and an output of its own."""

    input: Input | None = None
    output: Output | None = None

    def _settings(self) -> dict[str, object]:
        depth = ColorDepth.DEPTH_1_BIT if os.environ.get("NO_COLOR") else None
        # The menu is drawn again at each key, which the log does not need: it gets the answer alone.
        output = self.output or create_output(stdout=logbook.screen())
        given = {"input": self.input, "output": output, "color_depth": depth}
        return {name: value for name, value in given.items() if value is not None}

    def one(self, title: str, choices: Sequence[Choice]) -> str | None:
        question = questionary.select(
            title,
            [questionary.Choice(each.label, each.value) for each in choices],
            qmark="",
            pointer=">",
            instruction="(arrows, Enter; Esc or q goes back)",
            style=STYLE,
            **self._settings(),  # pyright: ignore[reportArgumentType] they go to the Application
        )
        chosen = cast("str | None", _with_back(question))
        logbook.event("menu", question=title, chosen=chosen)
        return chosen

    def several(self, title: str, choices: Sequence[Choice]) -> list[str] | None:
        question = questionary.checkbox(
            title,
            [questionary.Choice(each.label, each.value, checked=each.checked) for each in choices],
            qmark="",
            pointer=">",
            instruction="(Enter takes the marked line, Space ticks several; Esc or q goes back)",
            style=STYLE,
            **self._settings(),  # pyright: ignore[reportArgumentType] they go to the Application
        )
        keys = KeyBindings()
        _take_the_marked(question, keys)
        ticked = cast("list[str] | None", _with_back(question, keys))
        logbook.event("menu", question=title, chosen=ticked)
        return ticked
