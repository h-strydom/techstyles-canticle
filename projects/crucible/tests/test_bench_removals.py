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
from crucible.give.commands import Change, commands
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


@pytest.mark.parametrize("key", ["britons/longbowman", "britons/yeomen"])
def test_a_unit_and_a_technology_are_switched_off(key: str) -> None:
    catalogue = load()

    found = [c for effect in removal(catalogue.piece(key)) for c in commands(catalogue, effect)]

    assert found
    assert all(isinstance(c, Change) for c in found)
    assert isinstance(choose(catalogue, key, "removed"), Chosen)


def test_the_script_reads_whether_a_technology_is_switched_off_for_both_players() -> None:
    catalogue = load()
    found = planned(catalogue, "britons/yeomen:removed")
    ((number,),) = [catalogue.technologies["Yeomen"][:1]]
    players = tuple(sorted({line.player for line in found.lines}))

    text = script(found, players, {})

    assert len(players) == 2
    assert all(f"xsGetTechState({number}, {player})" in text for player in players)


@pytest.mark.parametrize(("state", "verdict"), [(5.0, PROVEN), (1.0, WRONG)])
def test_only_a_technology_that_reads_as_disabled_is_proven_taken(state: float, verdict: str) -> None:
    found = planned(load(), "britons/yeomen:removed")
    data = content(found, given(lambda _: state, base=1.0))

    (said,) = judge(load(), found, read(data, found.mark))

    assert said.what == verdict
