"""A borrowed effect leaves out nothing of the game's commands that no other effect of the piece gives."""

from dataclasses import replace
from pathlib import Path

import pytest

from crucible.bench.group import Chosen, choose
from crucible.bench.measures import RESOURCE
from crucible.civs.load import Catalogue, load
from crucible.civs.official import compare
from crucible.civs.unsaid import UNSAID
from crucible.give.commands import commands
from crucible.give.model import Change
from techtree.tree import load as load_tree

CATALOGUE = load()
_GAME = Path.home() / ".local/share/canticle/techtree/aoe2-de.json"
if not _GAME.is_file():
    pytest.skip("This computer has no data that was read from the game.", allow_module_level=True)
TREE = load_tree(_GAME)
_CHARGE_EVENT = 61


def _without(name: str, what: str) -> Catalogue:
    found = CATALOGUE.borrowed[name]
    short = replace(found, commands=tuple(each for each in found.commands if each[3] != what))
    return replace(CATALOGUE, borrowed={**CATALOGUE.borrowed, name: short})


def _said(catalogue: Catalogue, key: str) -> set[str]:
    return {each.what for each in compare(TREE, catalogue) if each.piece == key}


def test_the_charged_blow_has_the_event_that_strikes() -> None:
    piece = CATALOGUE.piece("romans/comitatenses")
    given = [each for effect in piece.versions["normal"] for each in commands(CATALOGUE, effect)]

    assert {"59", "60", "61", "62"} <= {each.what for each in given if isinstance(each, Change)}
    assert UNSAID not in _said(CATALOGUE, "romans/comitatenses")


def test_a_command_left_out_is_reported() -> None:
    assert _said(_without("charged_blow", str(_CHARGE_EVENT)), "romans/comitatenses") >= {UNSAID}


def test_the_bench_expects_what_the_data_has_and_not_what_we_give() -> None:
    found = choose(_without("charged_blow", str(_CHARGE_EVENT)), "romans/comitatenses", "normal")

    assert isinstance(found, Chosen)
    assert _CHARGE_EVENT in {each.key.attribute for each in found.measures}


def test_the_pastures_leave_no_farm_research_on_the_mill() -> None:
    piece = CATALOGUE.piece("khitans/pastures")
    given = [each for effect in piece.versions["normal"] for each in commands(CATALOGUE, effect)]

    off = {each.target for each in given if isinstance(each, Change) and each.effect == "cDisableTech"}
    assert {12, 13, 14, 216} <= off


def test_the_bench_does_not_judge_gold_that_the_forced_ages_pay_out() -> None:
    found = choose(CATALOGUE, "spanish/tech_gold", "normal")

    assert isinstance(found, Chosen)
    gold = {each.op for each in found.measures if each.key.kind == RESOURCE and each.key.number == 3}
    assert gold == {"unjudged"}
