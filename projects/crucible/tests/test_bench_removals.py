"""The bench reads whether an own piece can be taken away, and only then can something else stand there."""

from pathlib import Path

import pytest
from bench_matches import GAME, content, given, planned, repository

from crucible.bench.group import Chosen, choose
from crucible.bench.judge import PROVEN, WRONG, judge
from crucible.bench.reading import script
from crucible.bench.record import Places, record, unbacked
from crucible.bench.result import read
from crucible.civs.load import load
from crucible.civs.offer import removal_fault
from crucible.give.commands import commands
from crucible.give.model import Change
from crucible.give.take import removal

SHEPHERDS = "britons/shepherds"


def test_what_is_taken_away_is_read_in_its_own_civilization() -> None:
    chosen = choose(load(), SHEPHERDS, "removed")

    assert isinstance(chosen, Chosen)
    assert chosen.civilization == "BRITONS"


def test_a_match_that_shows_the_taking_away_proves_it(tmp_path: Path) -> None:
    found = planned(load(), f"{SHEPHERDS}:removed")
    root, folder = repository(tmp_path / "repository")
    result = tmp_path / "result.xsdat"
    # The control keeps the bonus. The player with the removal reads what it was without it.
    _ = result.write_bytes(content(found, given(lambda rate: rate / 1.25, base=1.25)))

    _ = record(load(folder), found, result, GAME, Places(root, folder))

    assert not removal_fault(load(folder), load(folder).piece(SHEPHERDS), root)
    assert unbacked(load(folder), root) == []


@pytest.mark.parametrize(("left", "verdict"), [(1.0, PROVEN), (1.25, WRONG)])
def test_a_bonus_that_stays_is_no_proof(left: float, verdict: str) -> None:
    found = planned(load(), f"{SHEPHERDS}:removed")
    data = content(found, given(lambda _: left, base=1.25))

    (said,) = judge(load(), found, read(data, found.mark))

    assert said.what == verdict


# What a unit with an Elite form loses is read in a castle match, not here.
@pytest.mark.parametrize(("key", "read_here"), [("britons/longbowman", False), ("britons/yeomen", True)])
def test_a_unit_and_a_technology_are_switched_off(key: str, read_here: bool) -> None:
    catalogue = load()

    found = [c for effect in removal(catalogue.piece(key)) for c in commands(catalogue, effect)]

    assert found
    assert all(isinstance(c, Change) for c in found)
    assert isinstance(choose(catalogue, key, "removed"), Chosen) == read_here


def test_the_script_compares_the_state_with_the_constant_of_the_game() -> None:
    catalogue = load()
    found = planned(catalogue, "britons/yeomen:removed")
    ((number,),) = [catalogue.technologies["Yeomen"][:1]]
    players = tuple(sorted({line.player for line in found.lines}))

    text = script(found, players, {})

    assert len(players) == 2
    assert all(f"xsGetTechState({number}, {player}) == cTechStateDisabled" in text for player in players)


@pytest.mark.parametrize(("switched_off", "verdict"), [(1.0, PROVEN), (0.0, WRONG)])
def test_only_a_technology_that_is_switched_off_is_proven_taken(switched_off: float, verdict: str) -> None:
    found = planned(load(), "britons/yeomen:removed")
    data = content(found, given(lambda _: switched_off, base=0.0))

    (said,) = judge(load(), found, read(data, found.mark))

    assert said.what == verdict
