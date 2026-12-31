"""Boons are shown by matches of their own, so that the two battle matches stay as they are."""

import subprocess
from importlib.resources import files
from pathlib import Path

from seen_reports import CATALOGUE, MATCH, POOL, numbers
from test_melee_seen_record import file_of, places_in
from test_scripts_in_game_language import CHECKER

from crucible.bench.judge import PROVEN, WRONG
from crucible.melee import pool as pools
from crucible.melee.model import Kind
from crucible.melee.seen.__main__ import main
from crucible.melee.seen.judge import judge, uncaught
from crucible.melee.seen.plan import BATTLE_BOONS, boon_plans
from crucible.melee.seen.record import record, unbacked
from scenarios.library import opened

PLANS = boon_plans(CATALOGUE, POOL, mark=4403)
BOONS = {each.id for each in POOL.modifiers if each.kind is Kind.BOON and not each.wild}  # test_wild_seen has the wild


def test_the_battle_matches_keep_their_three_boons() -> None:
    assert {g.id for g in MATCH.given if g.id in BOONS} == set(BATTLE_BOONS)


def test_every_other_boon_is_given_once_and_no_player_has_two_that_change_one_number() -> None:
    given = [g.id for found in PLANS for g in found.given if not g.withheld]
    assert sorted(given) == sorted(BOONS - set(BATTLE_BOONS))
    modifiers = {each.id: each for each in POOL.modifiers}
    for found in PLANS:
        assert len(found.civs) == 8
        assert sum(g.withheld for g in found.given) == 1
        for player in range(1, 9):
            changed = [line.key for line in found.lines if line.player == player]
            assert len(changed) == len(set(changed))
            assert len(modifiers) > 0


def test_a_good_report_proves_every_boon_and_the_trap_says_no() -> None:
    for found in PLANS:
        report = judge(CATALOGUE, POOL, found, numbers(found))
        assert not {g.id: v.why for g, v in report.numbers.items() if v.what != PROVEN and not g.withheld}
        assert [v.what for g, v in report.numbers.items() if g.withheld] == [WRONG]
        assert uncaught(report) == []
        assert not report.play


def test_the_proofs_fill_the_pool_with_boons(tmp_path: Path) -> None:
    places = places_in(tmp_path)
    for found in PLANS:
        file = file_of(tmp_path / f"{found.name}.xsdat", numbers(found), found.mark)
        _ = record(CATALOGUE, POOL, found, file, places)
    offered = pools.offered(pools.load(places.pool), tmp_path)
    assert {each.id for each in offered.modifiers} >= BOONS - set(BATTLE_BOONS)
    assert unbacked(CATALOGUE, pools.load(places.pool), tmp_path) == []


def test_their_scripts_are_sound(tmp_path: Path) -> None:
    assert main(["make", "--boons", "--out", str(tmp_path)]) == 0
    written = sorted(tmp_path.glob("canticle-melee-boons-*.aoe2scenario"))
    assert len(written) == len(PLANS)
    for path in written:
        script = tmp_path / "match.xs"
        effects = opened(path).trigger_manager.triggers[0].effects
        _ = script.write_text("\n".join(each.message for each in effects), encoding="utf-8")
        checker = str(files("AoE2ScenarioParser") / CHECKER)
        found = subprocess.run([checker, str(script)], capture_output=True, text=True, check=False)
        assert found.returncode == 0, found.stdout
