"""The menu with a scripted asker, and the questions with typed keys."""

from collections.abc import Sequence
from pathlib import Path

import pytest
from made_home import EGYPT, HITTITES
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from canticle import campaigns, checkout
from canticle.asker import Choice, Terminal
from canticle.menu import ALL, installable, menu
from canticle.options import Options
from ror_missions.live import Live

UP, DOWN, ENTER, SPACE, ESCAPE, CTRL_C = "\x1b[A", "\x1b[B", "\r", " ", "\x1b", "\x03"
THREE = [Choice("a", "A"), Choice("b", "B"), Choice("c", "C")]


class Script:
    """Answers in turn, and keeps what was asked."""

    def __init__(self, *answers: str | list[str] | None) -> None:
        self.answers: list[str | list[str] | None] = list(answers)
        self.asked: list[tuple[str, list[str]]] = []

    def _next(self, title: str, choices: Sequence[Choice]) -> str | list[str] | None:
        self.asked.append((title, [choice.value for choice in choices]))
        return self.answers.pop(0)

    def one(self, title: str, choices: Sequence[Choice]) -> str | None:
        answer = self._next(title, choices)
        assert not isinstance(answer, list)
        return answer

    def several(self, title: str, choices: Sequence[Choice]) -> list[str] | None:
        answer = self._next(title, choices)
        assert not isinstance(answer, str)
        return answer


def _mods(profile: Path) -> list[str]:
    local = profile / "mods" / "local"
    return sorted(path.name for path in local.iterdir()) if local.is_dir() else []


def test_installs_the_ticked_and_removes_them_again(profile: Path) -> None:
    ask = Script("install", [EGYPT, HITTITES], "remove", [HITTITES], "leave")
    assert menu(ask, Options()) == 0
    assert _mods(profile) == [EGYPT]
    removable = ask.asked[3][1]
    assert sorted(removable) == [EGYPT, HITTITES]


def test_all_finished_takes_them_without_the_published(profile: Path) -> None:
    assert menu(Script("install", [ALL], None), Options()) == 0
    assert EGYPT in _mods(profile)
    assert HITTITES not in _mods(profile)


@pytest.mark.parametrize("entry", ["install", "clear"])
@pytest.mark.parametrize("answer", [None, []])
def test_going_back_changes_nothing(entry: str, answer: list[str] | None, profile: Path) -> None:
    ask = Script(entry, answer, None)
    assert menu(ask, Options()) == 0
    assert _mods(profile) == []
    assert not (profile / "canticle-cleared").exists()


def test_remove_with_nothing_of_ours_asks_nothing(profile: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ask = Script("remove", None)
    assert menu(ask, Options()) == 0
    assert len(ask.asked) == 2
    assert not (profile / "mods").exists()
    assert "nothing" in capsys.readouterr().out


def test_clear_keeps_its_own_question(profile: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    scenario = profile / "resources" / "_common" / "scenario" / "mine.aoe2scenario"
    scenario.parent.mkdir(parents=True)
    _ = scenario.write_bytes(b"x")

    def no(_: str) -> str:
        return "no"

    monkeypatch.setattr("builtins.input", no)
    assert menu(Script("clear", ["scenarios"], None), Options()) == 0
    assert scenario.is_file()


def test_finished_campaigns_come_first_and_the_others_are_marked() -> None:
    labels = [choice.label for choice in installable()][:-1]
    marked = ["unfinished" in label or "for testing" in label for label in labels]
    assert marked == sorted(marked)
    assert any(marked)


def test_a_campaign_that_waits_for_a_test_says_so() -> None:
    labels = [choice.label for choice in installable()]
    assert any("Ave Caesar" in label and "for testing" in label for label in labels)


@pytest.mark.usefixtures("profile")
@pytest.mark.parametrize(("code", "questions"), [(0, 1), (2, 2)])
def test_after_an_update_the_menu_ends(code: int, questions: int, monkeypatch: pytest.MonkeyPatch) -> None:
    def update(*, dry_run: bool) -> int:
        assert not dry_run
        return code

    monkeypatch.setattr(checkout, "update", update)
    ask = Script("update", None)
    assert menu(ask, Options()) == 0
    assert len(ask.asked) == questions


def test_two_quick_enters_build_neither_everything_nor_a_published_one(monkeypatch: pytest.MonkeyPatch) -> None:
    # The campaign that would be first by its own order.
    first = Live("ascent-of-egypt", 1, EGYPT, "egypt", "https://example.invalid/egypt")
    monkeypatch.setattr(campaigns, "live_campaigns", lambda: [first])
    with create_pipe_input() as pipe:
        pipe.send_text(ENTER)
        chosen = Terminal(pipe, DummyOutput()).several("?", installable())
    assert chosen not in ([ALL], [EGYPT])
    assert installable()[-1].value == ALL
    marks = [
        ("unfinished" in each.label or "for testing" in each.label, "on the mod site" in each.label)
        for each in installable()[:-1]
    ]
    assert marks == sorted(marks)
    assert (False, True) in marks


def _typed(keys: str, *, several: bool = False) -> object:
    with create_pipe_input() as pipe:
        pipe.send_text(keys)
        ask = Terminal(pipe, DummyOutput())
        return ask.several("?", THREE) if several else ask.one("?", THREE)


@pytest.mark.parametrize(
    ("keys", "chosen"),
    [(ENTER, "a"), (DOWN + ENTER, "b"), (DOWN + DOWN + UP + ENTER, "b"), (ESCAPE, None), ("q", None)],
)
def test_one_is_chosen_with_arrows(keys: str, chosen: str | None) -> None:
    assert _typed(keys) == chosen


@pytest.mark.parametrize(
    ("keys", "chosen"),
    [
        (SPACE + DOWN + DOWN + SPACE + ENTER, ["a", "c"]),
        (SPACE + DOWN + ENTER, ["a"]),
        (ENTER, ["a"]),
        (DOWN + ENTER, ["b"]),
        (ESCAPE, None),
        (SPACE + "q", None),
    ],
)
def test_several_are_ticked_with_space(keys: str, chosen: list[str] | None) -> None:
    assert _typed(keys, several=True) == chosen


@pytest.mark.parametrize("several", [False, True])
def test_ctrl_c_stops(several: bool) -> None:
    with pytest.raises(KeyboardInterrupt):
        _ = _typed(CTRL_C, several=several)
