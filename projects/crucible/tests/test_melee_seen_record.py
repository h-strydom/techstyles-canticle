"""The matches are written, a report is judged from its file, and the pool offers only what it showed."""

import json
import shutil
import struct
import subprocess
from importlib.resources import files
from pathlib import Path
from typing import cast

import pytest
from seen_reports import CATALOGUE, MATCH, POOL, good
from test_scripts_in_game_language import CHECKER

from crucible.bench.reading import MAGIC, VERSION
from crucible.bench.result import Values
from crucible.melee import pool as pools
from crucible.melee.model import Setup
from crucible.melee.prices import load as prices
from crucible.melee.roll import roll
from crucible.melee.seen.__main__ import main
from crucible.melee.seen.plan import FIRST, KINGS_GONE, load_plan, shown
from crucible.melee.seen.record import Places, TrapError, record, unbacked
from scenarios.library import opened

REPOSITORY = Path(__file__).parents[3]


def file_of(path: Path, values: Values, mark: int = MATCH.mark, *, cut: int = 0) -> Path:
    """Write values as the game does, stage by stage."""
    content = struct.pack("<3i", MAGIC, VERSION, mark)
    for stage in sorted({stage for _, stage in values}):
        for (line, at), value in values.items():
            if at == stage:
                content += struct.pack("<iif", line, stage, value)
        content += struct.pack("<iif", -1, stage, 0.0)
    _ = path.write_bytes(content[: len(content) - cut])
    return path


def places_in(tmp_path: Path) -> Places:
    copy = tmp_path / "pool.json"
    _ = shutil.copy(pools.FILE, copy)
    raw = cast("dict[str, list[dict[str, object]]]", json.loads(copy.read_text(encoding="utf-8")))
    raw["goals"], raw["enemies"] = [], []
    for each in raw["modifiers"]:
        _ = each.pop("proof", None)
    _ = copy.write_text(json.dumps(raw), encoding="utf-8")
    return Places(tmp_path, copy, CATALOGUE.game)


def test_a_good_report_fills_the_pool_so_that_a_battle_can_be_rolled(tmp_path: Path) -> None:
    places = places_in(tmp_path)
    _ = record(CATALOGUE, POOL, MATCH, file_of(tmp_path / "r.xsdat", good()), places)
    found = pools.offered(pools.load(places.pool), tmp_path)
    assert [each.civ for each in found.opponents] == list(FIRST[0])
    assert {each.id for each in found.goals} == {"king", "raze"}
    assert {each.id for each in found.modifiers} == {each.id for each in shown(POOL)}
    curses = {each.id for each in found.modifiers if each.kind.value == "curse"}
    assert all({"king", "raze", "full_stores", *curses} <= set(each.seen) for each in found.opponents)
    assert unbacked(CATALOGUE, pools.load(places.pool), tmp_path) == []
    assert roll(found, prices(), Setup(seed=1, difficulty="hard")).enemies
    assert len(places.pool.read_text(encoding="utf-8").splitlines()) < 150  # far below the 500 refused


def test_a_proof_that_the_record_does_not_bear_out_is_named(tmp_path: Path) -> None:
    places = places_in(tmp_path)
    _ = record(CATALOGUE, POOL, MATCH, file_of(tmp_path / "r.xsdat", good()), places)
    text = places.pool.read_text(encoding="utf-8").replace(f"melee-{MATCH.mark} enemy Goths", "by hand")
    _ = places.pool.write_text(text, encoding="utf-8")
    assert unbacked(CATALOGUE, pools.load(places.pool), tmp_path) == ["Goths"]


def test_the_shipped_pool_is_borne_out_by_its_records() -> None:
    assert unbacked(CATALOGUE, pools.load(), REPOSITORY) == []


def test_a_half_written_report_writes_nothing(tmp_path: Path) -> None:
    places = places_in(tmp_path)
    before = places.pool.read_bytes()
    file = file_of(tmp_path / "r.xsdat", {k: v for k, v in good().items() if k[1] <= 2}, cut=5)
    with pytest.raises(TrapError):
        _ = record(CATALOGUE, POOL, MATCH, file, places)
    assert places.pool.read_bytes() == before
    kept = tmp_path / "projects" / "crucible" / "proofs" / f"melee-{MATCH.mark}-not-judged.json"
    assert '"values":[[' in kept.read_text(encoding="utf-8")


def test_a_goal_that_a_later_match_refutes_loses_its_proof(tmp_path: Path) -> None:
    places = places_in(tmp_path)
    _ = record(CATALOGUE, POOL, MATCH, file_of(tmp_path / "r.xsdat", good()), places)
    refuted = good() | {(MATCH.play_line(8, "out"), KINGS_GONE): 1}
    _ = record(CATALOGUE, POOL, MATCH, file_of(tmp_path / "s.xsdat", refuted), places)
    assert [each.id for each in pools.load(places.pool).goals if each.proof] == ["raze"]


def test_the_matches_are_written_with_their_plans(tmp_path: Path) -> None:
    assert main(["make", "Franks", "--out", str(tmp_path)]) == 0
    found = load_plan(tmp_path / "canticle-melee-1.plan.json")
    assert found.civs[:2] == ("Franks", "Franks")
    assert len(set(found.civs[1:])) == 7
    assert (tmp_path / "canticle-melee-1.aoe2scenario").stat().st_size > 0


def test_the_script_of_a_match_is_sound(tmp_path: Path) -> None:
    """The checker that comes with the scenario library reads it. It cannot run it."""
    assert main(["make", "--out", str(tmp_path)]) == 0
    for number in (1, 2):
        effects = opened(tmp_path / f"canticle-melee-{number}.aoe2scenario").trigger_manager.triggers[0].effects
        script = tmp_path / "match.xs"
        _ = script.write_text("\n".join(each.message for each in effects), encoding="utf-8")
        checker = str(files("AoE2ScenarioParser") / CHECKER)
        found = subprocess.run([checker, str(script)], capture_output=True, text=True, check=False)
        assert found.returncode == 0, found.stdout
