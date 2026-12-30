"""A unit with an Elite form is proven by a castle match, and only by one in which everything can be seen."""

import json
from dataclasses import replace
from pathlib import Path

import pytest
from bench_matches import GAME, repository
from castle_matches import Otherwise, played

from crucible.bench import castle
from crucible.bench.__main__ import main
from crucible.bench.castle import BORROWED, BY_ITSELF, CONTROL, NOTHING, TAKEN, CastlePlan
from crucible.bench.castle_judge import judge
from crucible.bench.judge import NOT_MEASURABLE, PROVEN, WRONG
from crucible.bench.record import Places, TrapError, record, unbacked
from crucible.bench.result import read
from crucible.civs.load import BadDataError, load
from crucible.civs.offer import proof_fault
from crucible.give import elite
from crucible.give.commands import UndeliverableError, commands
from crucible.give.model import Change
from crucible.give.sent import sent
from crucible.give.take import REMOVED, effects_of

TARKAN = "huns/tarkan"


def _plan(*keys: str) -> CastlePlan:
    return castle.plan(load(), keys or (TARKAN,), "canticle-bench-castle-1", 77)


def _said(found: CastlePlan, change: Otherwise | None = None) -> dict[str, str]:
    roles = {each.player: each.role for each in found.holders}
    return {roles[v.subject.player]: v.what for v in judge(found, read(played(found, change), found.mark))}


def test_a_match_in_which_everything_works_proves_the_unit_and_the_taking_away() -> None:
    assert _said(_plan()) == {TAKEN: PROVEN, BORROWED: PROVEN, BY_ITSELF: PROVEN}


@pytest.mark.parametrize(
    ("role", "field", "read_instead"),
    [
        (BORROWED, "available", 0.0),
        (BORROWED, "ordered", 0.0),
        (BY_ITSELF, "hp", 100.0),
        (TAKEN, "available", 1.0),
        (TAKEN, "state", 1.0),
    ],
)
def test_what_the_game_does_not_do_is_wrong_for_that_player_only(role: str, field: str, read_instead: float) -> None:
    said = _said(_plan(), lambda who, _, what, value: read_instead if (who, what) == (role, field) else value)

    assert said[role] == WRONG
    assert [each for each, what in said.items() if what != PROVEN] == [role]


def test_a_control_that_cannot_research_leaves_nothing_measured() -> None:
    said = _said(_plan(), lambda who, _, what, value: 0.0 if (who, what) == (CONTROL, "ordered") else value)

    assert set(said.values()) == {NOT_MEASURABLE}


def _record(found: CastlePlan, folder: Path, change: Otherwise | None = None) -> Places:
    root, data = repository(folder / "repository")
    result = folder / "match.xsdat"
    _ = result.write_bytes(played(found, change))
    places = Places(root, data)
    _ = record(load(), found, result, GAME, places)
    return places


def test_a_match_in_which_anyone_can_train_the_unit_proves_nothing(tmp_path: Path) -> None:
    def anyone(who: str, _: int, what: str, value: float) -> float:
        return 1.0 if (who, what) == (NOTHING, "available") else value

    with pytest.raises(TrapError):
        _ = _record(_plan(), tmp_path, anyone)


@pytest.mark.parametrize("way", [elite.RESEARCH, elite.BY_ITSELF])
def test_the_proof_is_of_the_way_that_battles_use_and_holds(
    way: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = _plan()
    monkeypatch.setattr(elite, "WAY", way)
    places = _record(found, tmp_path)
    catalogue = load(places.data)
    piece = catalogue.piece(TARKAN)

    for version in ("normal", REMOVED):
        assert proof_fault(catalogue, piece, version, places.repository) == ""
    assert piece.proofs["normal"].delivered == sent(catalogue, effects_of(piece, "normal"), way).delivered
    assert unbacked(catalogue, places.repository) == []


def test_the_two_ways_are_told_apart_by_a_proof() -> None:
    catalogue = load()
    effects = effects_of(catalogue.piece(TARKAN), "normal")

    assert sent(catalogue, effects, elite.RESEARCH) != sent(catalogue, effects, elite.BY_ITSELF)


def test_a_civilization_that_loses_the_unit_loses_its_elite_research() -> None:
    catalogue = load()
    research = catalogue.elite_of(("Tarkan",))
    assert research

    (taken,) = effects_of(catalogue.piece(TARKAN), REMOVED)

    assert research.research in {
        c.target for c in commands(catalogue, taken) if isinstance(c, Change) and c.effect == "cDisableTech"
    }


@pytest.mark.parametrize("key", ["britons/shepherds", "franks/missing"])
def test_a_castle_match_refuses_what_it_cannot_try(key: str) -> None:
    with pytest.raises((UndeliverableError, BadDataError)):
        _ = castle.unit_of(load(), key)


def test_two_units_share_the_borrowing_players() -> None:
    found = _plan("goths/huskarl", TARKAN)

    assert len(found.holders) <= 7  # player 1 is the person at the game
    assert [len(each.units) for each in found.holders if each.role == BORROWED] == [2]
    assert set(_said(found).values()) == {PROVEN}


def test_the_commands_write_matches_and_read_them(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert main(["castle", "--out", str(tmp_path)]) == 0
    plans = sorted(tmp_path.glob("*.plan.json"))
    assert len(plans) == len(castle.DEFAULT)
    assert all(path.with_name(path.name.replace(".plan.json", ".aoe2scenario")).is_file() for path in plans)

    root, _ = repository(tmp_path / "repository")
    monkeypatch.setattr("crucible.bench.__main__.REPOSITORY", root)
    monkeypatch.setattr("crucible.bench.__main__.Places", lambda at: Places(at, tmp_path / "data-written"))
    found = castle.from_stored(json.loads(plans[0].read_text(encoding="utf-8")))
    result = tmp_path / "match.xsdat"
    _ = result.write_bytes(played(found))

    assert main(["read", str(plans[0]), str(result), "--game", GAME]) == 0
    assert list((tmp_path / "data-written" / "proofs").glob("*.json"))


def test_the_units_still_to_prove_are_put_two_in_a_match(tmp_path: Path) -> None:
    assert main(["castle", "--todo", "--out", str(tmp_path)]) == 0

    plans = [castle.from_stored(json.loads(p.read_text(encoding="utf-8"))) for p in tmp_path.glob("*.plan.json")]
    keys = [unit.key for plan in plans for unit in plan.units]
    assert len(set(keys)) == len(keys)
    assert TARKAN in keys
    assert max(len(plan.units) for plan in plans) == castle.PER_MATCH


def _never(*_: object) -> None:
    pytest.fail("a proof was written")


def test_a_look_into_a_battle_says_whether_the_unit_came_and_writes_no_proof(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    assert main(["arrival", "--out", str(tmp_path)]) == 0
    plan = tmp_path / "canticle-bench-arrival.plan.json"
    found = castle.from_stored(json.loads(plan.read_text(encoding="utf-8")))
    assert found.arrival
    assert (tmp_path / "canticle-bench-arrival.aoe2scenario").is_file()
    monkeypatch.setattr("crucible.bench.__main__.record", _never)
    result = tmp_path / "match.xsdat"
    _ = result.write_bytes(played(replace(found)))
    _ = capsys.readouterr()

    assert main(["read", str(plan), str(result), "--game", GAME]) == 0
    assert "goths/huskarl" in capsys.readouterr().out
