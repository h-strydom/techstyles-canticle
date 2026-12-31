"""The page on which the owner reads every piece."""

import html
from pathlib import Path

import pytest

from crucible.civs import __main__ as command
from crucible.civs.load import load
from crucible.civs.page import notes, page
from crucible.civs.parts import TEAM
from crucible.civs.words import Words

CATALOGUE = load()
TEXT = page(CATALOGUE)


def test_every_civilization_has_a_table_and_the_new_ones_say_so() -> None:
    assert TEXT.count("<table>") == len({each.civ for each in CATALOGUE.pieces.values()}) == 56
    assert TEXT.count('<span class="new">new, proposed</span></h2>') == len(
        {each.civ for each in CATALOGUE.pieces.values() if each.proposed}
    )


def test_every_card_is_on_it() -> None:
    words = Words(CATALOGUE)
    for piece in CATALOGUE.pieces.values():
        for version in piece.versions:
            said = words.card(piece, version).replace(TEAM, "").split(" Age). ")[-1]
            assert html.escape(said) in TEXT


def test_it_needs_no_other_file() -> None:
    assert "<link" not in TEXT
    assert "<script" not in TEXT
    assert "src=" not in TEXT
    assert "url(" not in TEXT


def test_the_questions_are_few_and_each_has_a_suggestion() -> None:
    asked = notes().questions
    assert 0 < len(asked) <= 15
    assert all(each.ask and each.suggest for each in asked)


def test_the_command_writes_the_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "pieces.html"
    assert command.main(["page", "--out", str(out)]) == 0
    assert out.read_text(encoding="utf-8") == TEXT
    assert "pieces.html" in capsys.readouterr().out
