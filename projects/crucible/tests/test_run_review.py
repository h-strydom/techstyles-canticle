import json
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from melee_battles import PRICES
from run_rules import RULES, only, opened, won

from crucible.civs.load import load
from crucible.give.commands import numbers_of
from crucible.melee import field_map, pool, save_file
from crucible.melee import progress as melee
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Setup
from crucible.melee.save import Save
from crucible.run import progress
from crucible.run.deal import deal
from crucible.run.rules import Rules

CATALOGUE = load()


LIVE = RULES.pool


def without(*ids: str, civs: tuple[str, ...] = ()) -> Rules:
    modifiers = tuple(m for m in LIVE.modifiers if m.id not in ids)
    opponents = tuple(o for o in LIVE.opponents if o.civ not in civs)
    return replace(RULES, pool=replace(LIVE, modifiers=modifiers, opponents=opponents))


def playable(save: Save, rules: Rules) -> None:
    found = progress.as_played(save, rules)[0]
    assert battle_of(found, rules.pool, 1).players
    assert progress.as_played(save, rules)[0] == found
    assert save.run
    assert found.number == save.run.battles[save.run.stage].number
    civs = {o.civ for o in rules.pool.opponents}
    assert {e.civ for e in found.enemies} <= civs


def test_1_a_lapsed_picked_boon_does_not_strand_the_run() -> None:
    save = won(opened())
    assert save.run
    boon = save.run.picks[0]
    playable(save, without(boon.id))


def test_1_a_lapsed_civilization_does_not_strand_the_run() -> None:
    save = progress.play(opened(), RULES)
    assert save.run
    playable(save, without(civs=(save.run.battles[0].enemies[0].civ,)))


def test_1_a_lapsed_boss_does_not_strand_the_run() -> None:
    rules = only("horde")
    save = opened(rules=rules)
    for _ in range(4):
        save = won(save, rules)
    playable(save, without("horde"))


@pytest.mark.parametrize(("rule", "buildings"), [("no_castles", (82, 1251)), ("no_monasteries", (104, 1806))])
def test_2_a_rule_takes_every_building_of_its_kind(rule: str, buildings: tuple[int, ...]) -> None:
    effect = next(m for m in pool.load().modifiers if m.id == rule).effects[0]
    assert set(buildings) <= set(numbers_of(CATALOGUE, effect))


def test_3_no_walls_is_not_dealt_onto_a_walled_start() -> None:
    horde = only("horde").themes[0]
    rules = replace(RULES, themes=(replace(horde, holds=("horde", "no_walls")),))
    for seed in range(30):
        for battle in deal(rules, seed)[1]:
            assert field_map.spec(battle).dials["start"] == "open"


def test_4_two_runs_of_one_save_deal_other_boons() -> None:
    dealt: set[frozenset[str]] = set()
    for seed in range(8):
        save = progress.play(opened(seed), RULES)
        assert save.run
        save, _ = progress.settle(save, melee.Result(save.run.mark, won=True), RULES)
        assert save.run
        dealt.add(frozenset(each.id for each in save.run.cards))
    assert len(dealt) > 4


def test_b_only_one_battle_is_out_at_a_time() -> None:
    save = progress.play(opened(), RULES)
    melee_rolled = melee.roll_next(save, LIVE, PRICES, Setup(1, "hard"))
    with pytest.raises(ValueError, match="Crucible"):
        _ = melee.start(melee_rolled)
    out = melee.start(melee.roll_next(opened(), LIVE, PRICES, Setup(1, "hard")))
    with pytest.raises(ValueError, match="Grand Melee"):
        _ = progress.play(out, RULES)


def test_c_the_item_takes_the_easiest_difficulty_that_was_played() -> None:
    save = opened()
    for difficulty in ("extreme", "easiest", "extreme", "extreme", "extreme"):
        save = progress.play(save, RULES)
        assert save.run
        save, paid = progress.settle(save, melee.Result(save.run.mark, won=True, difficulty=difficulty), RULES)
        if save.run:
            save = progress.pick(save, save.run.stage, 0, RULES)
    last, crowns = paid[-2:]
    assert last.item
    assert (last.item.difficulty, crowns.kind, crowns.amount) == ("easiest", "crowns", RULES.run.crowns["easiest"])


def test_a_run_without_enough_civilizations_can_be_left_and_stays_due() -> None:
    save = opened()
    assert save.run
    assert progress.withdraw(save, RULES) == save
    left = progress.withdraw(save, without(civs=tuple(o.civ for o in LIVE.opponents)))
    assert left.run is None
    assert left.runs == save.runs


@pytest.mark.parametrize("old", [{"theme": None}, {"theme": "a theme that is gone"}])
def test_a_save_with_a_run_without_a_theme_opens_and_gets_a_new_run(tmp_path: Path, old: dict[str, str | None]) -> None:
    file = tmp_path / "save.json"
    save_file.write(opened(), file)
    raw = cast("dict[str, dict[str, object]]", json.loads(file.read_text(encoding="utf-8")))
    stored = raw["run"]
    del stored["theme"], stored["upgrades"]
    stored["boss"] = "horde_king"
    stored |= {key: value for key, value in old.items() if value}
    _ = file.write_text(json.dumps(raw), encoding="utf-8")
    read = save_file.read(file)
    assert read.said == ""
    assert read.save
    assert read.save.run is None
    assert read.save.runs == 1
    assert progress.open_run(read.save, RULES, 2).run


def test_the_dials_of_a_theme_survive_the_save_file(tmp_path: Path) -> None:
    save = opened(rules=only("lean_years"))
    save_file.write(save, tmp_path / "save.json")
    assert save_file.read(tmp_path / "save.json").save == save


def test_a_battle_that_the_game_never_ends_can_be_given_up() -> None:
    save = progress.drop(progress.play(opened(), RULES))
    assert save.run
    assert melee.start(melee.roll_next(save, LIVE, PRICES, Setup(1, "hard"))).playing


def test_2_no_walls_takes_every_wall_and_gate() -> None:
    effect = next(m for m in pool.load().modifiers if m.id == "no_walls").effects[0]
    walls = {n for name, numbers in CATALOGUE.things.items() if "Wall" in name or "Gate" in name for n in numbers}
    assert walls <= set(numbers_of(CATALOGUE, effect))
