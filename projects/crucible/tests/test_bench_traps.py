"""A match carries traps. Unless each comes out wrong, nothing of it can be believed."""

from dataclasses import replace
from pathlib import Path

import pytest
from bench_matches import GAME, content, repository

from crucible.bench.__main__ import main
from crucible.bench.fresh import StaleError
from crucible.bench.group import CONTROL, Chosen, choose, matches
from crucible.bench.judge import PROVEN, WRONG, judge
from crucible.bench.measures import AVAILABLE
from crucible.bench.plan import Line, Plan, load_plan, plan
from crucible.bench.record import Places, TrapError, record
from crucible.bench.result import read
from crucible.civs.load import Catalogue, load

LUMBER = "celts/lumberjacks"  # A work rate. Its match plays Britons, who can take a trap of the Franks.
TRAP = "franks/mounted_hp"  # Hit points times 1.2 and more by age.
OTHER = "armenians/cheap_mule_carts"  # One player takes both traps only when they read different numbers.


def _chosen(catalogue: Catalogue, key: str) -> Chosen:
    found = choose(catalogue, key, "normal")
    assert isinstance(found, Chosen)
    return found


def _trapped(catalogue: Catalogue) -> Plan:
    traps = [_chosen(catalogue, TRAP), _chosen(catalogue, OTHER)]
    (match,) = matches([_chosen(catalogue, LUMBER)], traps=traps)
    return plan(catalogue, match, "canticle-bench-1", 123456)


def _played(catalogue: Catalogue, found: Plan, *, all_given: bool = False) -> bytes:
    """Write the file of a game in which every gift works, and also what was withheld if `all_given`."""
    changes = {
        (each.player, m.key, m.op, m.value, m.age)
        for each in found.subjects
        if all_given or not each.withheld
        for m in _chosen(catalogue, each.key).measures
    }

    def reading(line: Line, stage: int) -> float:
        value = 0.0 if line.key.kind == AVAILABLE else 100.0
        for player, key, op, by, age in sorted(changes, key=lambda c: c[4]):
            if (player, key) == (line.player, line.key) and line.player != CONTROL and stage and age <= stage - 1:
                value = {"times": value * by, "add": value + by, "is": by}[op]
        return value

    return content(found, reading)


def _record(tmp_path: Path, found: Plan, data: bytes, catalogue: Catalogue | None = None) -> tuple[Path, Path]:
    root, folder = repository(tmp_path / "repository")
    result = tmp_path / "result.xsdat"
    _ = result.write_bytes(data)
    _ = record(catalogue or load(folder), found, result, GAME, Places(root, folder))
    return root, folder


def test_a_match_has_a_shifted_and_a_withheld_trap_and_both_come_out_wrong(tmp_path: Path) -> None:
    catalogue = load()
    found = _trapped(catalogue)

    said = {
        (v.subject.key, v.subject.twisted, v.subject.withheld): v.what
        for v in judge(catalogue, found, read(_played(catalogue, found), found.mark))
    }

    assert said == {(LUMBER, False, False): PROVEN, (TRAP, True, False): WRONG, (OTHER, False, True): WRONG}
    _, folder = _record(tmp_path, found, _played(catalogue, found))
    assert list((folder / "proofs").glob("*.json")) == [folder / "proofs" / "celts.json"]


def test_a_match_whose_trap_was_not_caught_writes_nothing(tmp_path: Path) -> None:
    catalogue = load()
    found = _trapped(catalogue)

    with pytest.raises(TrapError):
        _ = _record(tmp_path, found, _played(catalogue, found, all_given=True))

    assert not list((tmp_path / "repository").rglob("bench-*.json"))
    assert not (tmp_path / "repository" / "data" / "proofs").exists()


@pytest.mark.parametrize("part", ["lacks_game", "elites_game", "trained_game"])
def test_data_of_another_game_is_not_believed(part: str, tmp_path: Path) -> None:
    catalogue = load()
    found = _trapped(catalogue)
    newer = replace(catalogue, **{part: "101.102.1"})

    with pytest.raises(StaleError):
        _ = _record(tmp_path, found, _played(catalogue, found), newer)


def test_the_scenario_does_not_give_what_is_withheld(tmp_path: Path) -> None:
    assert main(["make", f"{LUMBER}:normal", "--trap", "--out", str(tmp_path)]) == 0

    (path,) = tmp_path.glob("*.plan.json")
    found = load_plan(path)
    assert sorted((each.twisted, each.withheld) for each in found.subjects) == [
        (False, False),
        (False, True),
        (True, False),
    ]


def test_a_match_whose_players_have_no_room_for_a_trap_gets_one_more_player() -> None:
    catalogue = load()
    same = _chosen(catalogue, TRAP)

    (match,) = matches([same], traps=[same])

    assert sorted(each.trap for _, held in match.players for each in held) == ["", "shifted", "withheld"]
    assert len({number for number, _ in match.players}) == 3


def test_a_trap_that_was_given_otherwise_than_it_is_now_proves_nothing(tmp_path: Path) -> None:
    catalogue = load()
    found = _trapped(catalogue)
    subjects = tuple(replace(s, delivered="0" * 16) if s.trap else s for s in found.subjects)

    with pytest.raises(TrapError):
        _ = _record(tmp_path, replace(found, subjects=subjects), _played(catalogue, found))
