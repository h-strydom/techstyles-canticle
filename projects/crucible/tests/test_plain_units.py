"""A unit without an Elite form is offered only after a match in which another civilization trained it."""

import json
from pathlib import Path
from typing import cast

import pytest
from castle_matches import played

from crucible.bench import castle
from crucible.bench.__main__ import main
from crucible.bench.castle_judge import blind, judge
from crucible.bench.group import Chosen, choose
from crucible.bench.judge import PROVEN, WRONG
from crucible.bench.result import read
from crucible.civs.load import load
from crucible.civs.offer import proof_fault
from crucible.give.commands import commands
from crucible.give.model import Change
from crucible.give.script import script
from crucible.give.take import effects_of

PRIEST = "armenians/warrior_priest"
REPOSITORY = Path(__file__).parents[3]


@pytest.mark.parametrize("key", [PRIEST, "khitans/mounted_trebuchet", "italians/condottiero"])
def test_no_unit_is_offered_that_was_never_trained_in_a_match(key: str) -> None:
    catalogue = load()

    assert proof_fault(catalogue, catalogue.piece(key), "normal", REPOSITORY)
    assert not isinstance(choose(catalogue, key, "normal"), Chosen)  # "available" alone proves nothing


@pytest.mark.parametrize(("key", "button"), [(PRIEST, 10), ("italians/condottiero", 10)])
def test_it_goes_to_the_free_button_of_its_building(key: str, button: int) -> None:
    catalogue = load()
    given = [c for effect in effects_of(catalogue.piece(key), "normal") for c in commands(catalogue, effect)]

    assert f"cTrainButton, {button}." in script({1: given}, {1: (0, 0)})


@pytest.mark.parametrize(("came", "verdict"), [(True, PROVEN), (False, WRONG)])
def test_a_match_proves_it_by_the_unit_that_stands(came: bool, verdict: str) -> None:
    found = castle.plan(load(), (PRIEST, "italians/condottiero"), "canticle-bench-castle-plain-1", 7)
    content = played(found, lambda _, __, what, value: 0.0 if what == "count" and not came else value)
    values = read(content, found.mark)

    assert not found.arrival
    assert not blind(found, values)
    assert {each.what for each in judge(found, values)} == {verdict}


@pytest.mark.parametrize(
    ("key", "from_age"),
    [("italians/condottiero", 3), ("romans/legionary", 3), ("persians/savar", 3), ("armenians/warrior_priest", 2)],
)
def test_it_is_not_given_before_its_own_civilization_has_it(key: str, from_age: int) -> None:
    catalogue = load()
    given = [c for effect in effects_of(catalogue.piece(key), "normal") for c in commands(catalogue, effect)]

    assert {each.age for each in given if isinstance(each, Change)} == {from_age}


@pytest.mark.parametrize("field", ["available", "count"])
def test_a_unit_that_comes_too_soon_is_wrong(field: str) -> None:
    found = castle.plan(load(), ("italians/condottiero",), "canticle-bench-castle-plain-1", 7)
    # As if it were there from the start.
    content = played(found, lambda role, stage, what, value: 1.0 if (what, stage) == (field, 2) else value)

    assert {each.what for each in judge(found, read(content, found.mark))} == {WRONG}


def test_the_matches_for_them_are_written_and_leave_ships_out(tmp_path: Path) -> None:
    assert main(["castle", "--todo", "--out", str(tmp_path)]) == 0

    plans = [
        castle.from_stored(cast("castle.Stored", json.loads(p.read_text(encoding="utf-8"))))
        for p in tmp_path.glob("*-plain-*.plan.json")
    ]
    keys = {unit.key for plan in plans for unit in plan.units}
    assert PRIEST in keys
    assert not {"chinese/dragon_ship", "dravidians/thirisadai"} & keys
    assert max(each.player for plan in plans for each in plan.holders) <= 8
