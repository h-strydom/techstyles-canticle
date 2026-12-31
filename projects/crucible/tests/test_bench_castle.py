"""A unit with an Elite form is proven by a castle match, and only by one in which everything can be seen."""

import json
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from bench_matches import GAME, repository
from castle_matches import Otherwise, played, working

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
from scenarios.library import opened

AXEMAN = "franks/throwing_axeman"  # any second unit, beside the Longbowman


def _plan(*keys: str) -> CastlePlan:
    return castle.plan(load(), keys or (AXEMAN,), "canticle-bench-castle-1", 77)


def _by_itself_plan(monkeypatch: pytest.MonkeyPatch) -> CastlePlan:
    monkeypatch.setattr(elite, "WAY", elite.BY_ITSELF)
    return _plan()


def _planned(path: Path) -> CastlePlan:
    return castle.from_stored(cast("castle.Stored", json.loads(path.read_text(encoding="utf-8"))))


def _said(found: CastlePlan, change: Otherwise | None = None) -> dict[str, str]:
    roles = {each.player: each.role for each in found.holders}
    return {roles[v.subject.player]: v.what for v in judge(found, read(played(found, change), found.mark))}


def test_a_match_in_which_everything_works_proves_the_unit_and_the_taking_away() -> None:
    assert _said(_plan()) == {TAKEN: PROVEN, BORROWED: PROVEN}


@pytest.mark.parametrize(
    ("role", "field", "read_instead"),
    [
        (BORROWED, "available", 0.0),
        (BORROWED, "state", 1.0),
        (TAKEN, "available", 1.0),
        (TAKEN, "state", 1.0),
    ],
)
def test_what_the_game_does_not_do_is_wrong_for_that_player_only(role: str, field: str, read_instead: float) -> None:
    said = _said(_plan(), lambda who, _, what, value: read_instead if (who, what) == (role, field) else value)

    assert said[role] == WRONG
    assert [each for each, what in said.items() if what != PROVEN] == [role]


def test_a_control_that_cannot_research_leaves_nothing_measured() -> None:
    said = _said(_plan(), lambda who, _, what, value: 1.0 if (who, what) == (CONTROL, "state") else value)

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
    monkeypatch.setattr(elite, "WAY", way)
    found = _plan()
    places = _record(found, tmp_path)
    catalogue = load(places.data)
    piece = catalogue.piece(AXEMAN)

    for version in ("normal", REMOVED):
        assert proof_fault(catalogue, piece, version, places.repository) == ""
    assert piece.proofs["normal"].delivered == sent(catalogue, effects_of(piece, "normal"), way).delivered
    assert unbacked(catalogue, places.repository) == []


def test_the_two_ways_are_told_apart_by_a_proof() -> None:
    catalogue = load()
    effects = effects_of(catalogue.piece(AXEMAN), "normal")

    assert sent(catalogue, effects, elite.RESEARCH) != sent(catalogue, effects, elite.BY_ITSELF)


def test_a_civilization_that_loses_the_unit_loses_its_elite_research() -> None:
    catalogue = load()
    research = catalogue.elite_of(("Throwing Axeman",))
    assert research

    (taken,) = effects_of(catalogue.piece(AXEMAN), REMOVED)

    assert research.research in {
        c.target for c in commands(catalogue, taken) if isinstance(c, Change) and c.effect == "cDisableTech"
    }


@pytest.mark.parametrize("key", ["britons/shepherds", "franks/missing"])
def test_a_castle_match_refuses_what_it_cannot_try(key: str) -> None:
    with pytest.raises((UndeliverableError, BadDataError)):
        _ = castle.unit_of(load(), key)


def test_two_units_share_the_borrowing_players() -> None:
    found = _plan("britons/longbowman", AXEMAN)

    assert len(found.holders) <= 7  # player 1 is the person at the game
    assert [len(each.units) for each in found.holders if each.role == BORROWED] == [1, 1]  # as in a battle
    assert set(_said(found).values()) == {PROVEN}


def test_the_commands_write_matches_and_read_them(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assert main(["castle", "--out", str(tmp_path)]) == 0
    plans = sorted(tmp_path.glob("*.plan.json"))
    assert len(plans) == len(castle.DEFAULT)
    assert all(path.with_name(path.name.replace(".plan.json", ".aoe2scenario")).is_file() for path in plans)

    root, _ = repository(tmp_path / "repository")
    monkeypatch.setattr("crucible.bench.__main__.REPOSITORY", root)

    def places(at: Path) -> Places:
        return Places(at, tmp_path / "data-written")

    monkeypatch.setattr("crucible.bench.__main__.Places", places)
    found = _planned(plans[0])
    result = tmp_path / "match.xsdat"
    _ = result.write_bytes(played(found))

    assert main(["read", str(plans[0]), str(result), "--game", GAME]) == 0
    assert list((tmp_path / "data-written" / "proofs").glob("*.json"))


def test_the_units_still_to_prove_are_put_two_in_a_match(tmp_path: Path) -> None:
    assert main(["castle", "--todo", "--out", str(tmp_path)]) == 0

    plans = [_planned(p) for p in tmp_path.glob("*.plan.json")]
    keys = [unit.key for plan in plans for unit in plan.units]
    assert len(set(keys)) == len(keys)
    assert AXEMAN in keys
    sizes = {(not unit.research, len(plan.units)) for plan in plans for unit in plan.units}
    assert max(size for plain, size in sizes if not plain) == castle.PER_MATCH
    assert max(size for plain, size in sizes if plain) == castle.PLAIN_PER_MATCH


def _never(*_: object) -> None:
    pytest.fail("a proof was written")


def test_a_look_into_a_battle_says_whether_the_unit_came_and_writes_no_proof(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    assert main(["arrival", "--out", str(tmp_path)]) == 0
    plan = tmp_path / "canticle-bench-arrival-throwing_axeman.plan.json"
    found = _planned(plan)
    assert found.arrival
    assert (tmp_path / "canticle-bench-arrival-throwing_axeman.aoe2scenario").is_file()
    monkeypatch.setattr("crucible.bench.__main__.record", _never)
    result = tmp_path / "match.xsdat"
    _ = result.write_bytes(played(replace(found)))
    _ = capsys.readouterr()

    assert main(["read", str(plan), str(result), "--game", GAME]) == 0
    assert "franks/throwing_axeman" in capsys.readouterr().out


def _scaled(role: str, stage: int, field: str, value: float) -> float:
    """Give the unit's own civilization a factor on hit points, and the others more range in the Imperial Age."""
    if role == CONTROL and field in ("hp", "form_hp") and value > 0:
        return value * 1.2
    if role in (BORROWED, BY_ITSELF) and field in ("range", "form_range") and stage >= 3:
        return value + 1
    return value


def test_bonuses_of_either_civilization_do_not_make_a_working_unit_wrong(monkeypatch: pytest.MonkeyPatch) -> None:
    assert set(_said(_plan(), _scaled).values()) == {PROVEN}
    assert set(_said(_by_itself_plan(monkeypatch), _scaled).values()) == {PROVEN}


@pytest.mark.parametrize("role", [BORROWED, BY_ITSELF])
def test_a_unit_that_stays_as_it_was_is_wrong_whatever_the_bonuses(role: str, monkeypatch: pytest.MonkeyPatch) -> None:
    def stays(who: str, stage: int, field: str, value: float) -> float:
        kept = 100.0 if (who, field) == (role, "hp") and stage > 1 else value
        return _scaled(who, stage, field, kept)

    found = _by_itself_plan(monkeypatch) if role == BY_ITSELF else _plan()

    assert _said(found, stays)[role] == WRONG


def test_a_control_whose_second_unit_does_not_come_measures_nothing_and_keeps_the_proofs(tmp_path: Path) -> None:
    found = _plan()
    places = _record(found, tmp_path / "first")
    before = sorted((places.data / "proofs").glob("*.json"))
    kept = [path.read_text(encoding="utf-8") for path in before]

    def once(who: str, stage: int, field: str, value: float) -> float:
        return -1.0 if (who, field) == (CONTROL, "hp") and stage == 5 else value

    assert set(_said(found, once).values()) == {NOT_MEASURABLE}
    result = tmp_path / "again.xsdat"
    _ = result.write_bytes(played(found, once))
    _ = record(load(), found, result, GAME, places)
    assert [path.read_text(encoding="utf-8") for path in before] == kept


def test_a_player_with_nothing_who_can_train_in_the_imperial_age_spoils_the_match(tmp_path: Path) -> None:
    def later(who: str, stage: int, field: str, value: float) -> float:
        return 1.0 if (who, field) == (NOTHING, "available") and stage > 2 else value

    with pytest.raises(TrapError):
        _ = _record(_plan(), tmp_path, later)


def test_a_unit_that_no_castle_trains_is_left_out() -> None:
    with pytest.raises(UndeliverableError):
        _ = castle.unit_of(load(), "berbers/genitour")


def _arrival(folder: Path) -> tuple[Path, CastlePlan]:
    assert main(["arrival", "bengalis/ratha", "--out", str(folder)]) == 0
    plan = folder / "canticle-bench-arrival-ratha.plan.json"
    return plan, _planned(plan)


def test_the_battle_of_a_look_holds_the_borrowed_unit_and_takes_the_own_one(tmp_path: Path) -> None:
    _ = _arrival(tmp_path)

    scenario = opened(tmp_path / "canticle-bench-arrival-ratha.aoe2scenario")
    said = "".join(e.message for t in scenario.trigger_manager.triggers for e in t.effects)

    assert "xsEffectAmount(cEnableObject, 1759, cAttributeEnable, 0.000000, 1);" in said  # the Ratha
    assert "xsEffectAmount(cEnableObject, 8, cAttributeDisable, 0.000000, 1);" in said  # the Longbowman


def test_the_castle_of_a_look_stands_on_free_ground(tmp_path: Path) -> None:
    _ = _arrival(tmp_path)

    units = opened(tmp_path / "canticle-bench-arrival-ratha.aoe2scenario").unit_manager.get_all_units()
    (site,) = [u for u in units if u.unit_const == 82]

    assert not [u for u in units if u is not site and abs(u.x - site.x) < 2 and abs(u.y - site.y) < 2]


@pytest.mark.parametrize("way", [elite.RESEARCH, elite.BY_ITSELF])
def test_a_look_judges_the_way_that_the_battle_was_given(
    way: str, tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(elite, "WAY", way)
    plan, found = _arrival(tmp_path)
    result = tmp_path / "match.xsdat"

    def by_way(_: str, stage: int, field: str, _value: float) -> float:
        role = BY_ITSELF if way == elite.BY_ITSELF else BORROWED
        return working(role, stage, field)

    _ = result.write_bytes(played(found, by_way))
    _ = capsys.readouterr()

    assert main(["read", str(plan), str(result), "--game", GAME]) == 0
    assert "arrived" in capsys.readouterr().out


def test_matches_for_chosen_units_do_not_take_the_names_of_the_usual_ones(tmp_path: Path) -> None:
    assert main(["castle", "--out", str(tmp_path)]) == 0
    usual = set(tmp_path.glob("*.plan.json"))

    assert main(["castle", "franks/throwing_axeman", "japanese/samurai", "--out", str(tmp_path)]) == 0

    assert len(set(tmp_path.glob("*.plan.json"))) == len(usual) + 1


def test_a_unit_that_is_not_given_is_in_no_match_for_proofs(tmp_path: Path) -> None:
    assert main(["castle", "--todo", "--out", str(tmp_path)]) == 0

    plans = [_planned(p) for p in tmp_path.glob("*.plan.json")]
    assert not {"goths/huskarl", "huns/tarkan"} & {unit.key for plan in plans for unit in plan.units}


def test_the_match_for_the_held_units_tries_each_way_for_each_and_writes_no_proof_of_giving(tmp_path: Path) -> None:
    assert main(["castle", "--held", "--out", str(tmp_path)]) == 0
    (path,) = tmp_path.glob("*.plan.json")
    found = _planned(path)

    tried = {(each.role, key) for each in found.holders if each.role in elite.TRIED for key in each.units}
    assert tried == {(way, key) for way in elite.TRIED for key in ("goths/huskarl", "huns/tarkan")}
    assert max(each.player for each in found.holders) <= 8
    assert {each.what for each in judge(found, read(played(found), found.mark))} == {PROVEN}
    places = _record(found, tmp_path / "read")
    written = [
        cast("dict[str, dict[str, object]]", json.loads(p.read_text(encoding="utf-8")))
        for p in (places.data / "proofs").glob("*.json")
    ]
    assert not [f for f in written for key in castle.HELD if "normal" in f.get(key, {})]
