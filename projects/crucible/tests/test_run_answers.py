"""No theme takes away an answer that it promises to every civilization."""

import json
from typing import cast

from crucible.melee import pool
from crucible.melee.model import Kind
from crucible.run import themes

_RAW = cast("dict[str, list[dict[str, object]]]", json.loads(pool.FILE.read_text(encoding="utf-8")))
_CURSES = {each.id: each for each in pool.load().modifiers if each.kind is Kind.CURSE}


def test_every_curse_names_the_answers_that_it_weakens() -> None:
    kinds = {answer.kind for theme in themes.load() for answer in theme.answers}
    for each in _RAW["modifiers"]:
        if each["kind"] == "curse":
            assert set(cast("list[str]", each["weakens"])) <= kinds, each["id"]
    assert "raid" in _CURSES["hardy_people"].weakens


def test_no_theme_deals_a_curse_against_an_answer_that_it_promises_to_all() -> None:
    for theme in themes.load():
        promised = {answer.kind for answer in theme.answers if answer.common}
        dealt = [*theme.holds, *(c.id for battle in theme.curses for c in battle), *(c.id for c in theme.boss.curses)]
        for name in dealt:
            weakened = set(_CURSES[name].weakens) & promised if name in _CURSES else set[str]()
            assert not weakened, (theme.id, name, weakened)
