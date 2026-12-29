from dataclasses import replace

import pytest
from melee_battles import LIVE, PRICES
from mixing_proofs import proven
from run_rules import RULES, opened, shipped, won

from crucible.civs.load import load
from crucible.give.able import why_not
from crucible.give.commands import numbers_of
from crucible.melee import field_map, pool
from crucible.melee import progress as melee
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Setup
from crucible.melee.save import Save
from crucible.run import progress
from crucible.run.deal import deal
from crucible.run.rules import Rules, missing

CATALOGUE = load()


@pytest.fixture(scope="module")
def pieces(tmp_path_factory: pytest.TempPathFactory) -> Rules:
    return replace(RULES, stock=proven(tmp_path_factory.mktemp("repository")))


# Every modifier that the game can be given: the shipped ones, and the made-up Boons that have effects.
_ABLE = {m.id: m for m in (*LIVE.modifiers, *shipped(RULES).pool.modifiers) if not why_not(CATALOGUE, m.effects)}
SHIPPED = replace(RULES, pool=replace(LIVE, modifiers=tuple(_ABLE.values())))


def without(*ids: str, civs: tuple[str, ...] = ()) -> Rules:
    modifiers = tuple(m for m in SHIPPED.pool.modifiers if m.id not in ids)
    opponents = tuple(o for o in LIVE.opponents if o.civ not in civs)
    return replace(SHIPPED, pool=replace(LIVE, modifiers=modifiers, opponents=opponents))


def playable(save: Save, rules: Rules) -> None:
    found = progress.as_played(save, rules)[0]
    assert battle_of(found, rules.pool, 1).players
    assert progress.as_played(save, rules)[0] == found
    assert save.run
    assert found.number == save.run.battles[save.run.stage].number
    civs = {o.civ for o in rules.pool.opponents}
    assert {e.civ for e in found.enemies} <= civs


def test_1_a_lapsed_picked_boon_does_not_strand_the_run() -> None:
    save = won(opened(rules=SHIPPED), SHIPPED)
    assert save.run
    boon = save.run.picks[0].boon
    assert boon
    playable(save, without(boon.id))


def test_1_a_lapsed_civilization_does_not_strand_the_run() -> None:
    save = progress.play(opened(rules=SHIPPED))
    assert save.run
    playable(save, without(civs=(save.run.battles[0].enemies[0].civ,)))


def test_1_a_lapsed_boss_does_not_strand_the_run() -> None:
    save = opened(rules=SHIPPED)
    for _ in range(4):
        save = won(save, SHIPPED)
    playable(save, without("horde"))


@pytest.mark.parametrize(("rule", "buildings"), [("no_castles", (82, 1251)), ("no_monasteries", (104, 1806))])
def test_2_a_rule_takes_every_building_of_its_kind(rule: str, buildings: tuple[int, ...]) -> None:
    effect = next(m for m in pool.load().modifiers if m.id == rule).effects[0]
    assert set(buildings) <= set(numbers_of(CATALOGUE, effect))


def test_3_no_walls_is_not_dealt_onto_a_walled_start() -> None:
    for seed in range(120):
        for battle in deal(RULES, seed)[0]:
            if any(g.id == "no_walls" for g in battle.globals):
                assert field_map.spec(battle).dials["start"] == "open"


def test_4_two_runs_of_one_save_deal_other_cards(pieces: Rules) -> None:
    dealt: set[frozenset[str]] = set()
    for seed in range(8):
        save = progress.play(opened(seed, pieces))
        assert save.run
        save, _ = progress.settle(save, melee.Result(save.run.mark, won=True), pieces)
        assert save.run
        dealt.add(frozenset(c.piece for c in save.run.cards if c.piece))
    assert len(dealt) > 4


def test_a_a_rule_that_no_battle_shares_is_missing() -> None:
    rules = [m.id for m in LIVE.modifiers if m.plan]
    opponents = tuple(
        replace(o, seen={k: v for k, v in o.seen.items() if k not in rules or rules.index(k) == n % len(rules)})
        for n, o in enumerate(LIVE.opponents[:7])
    )
    said = " ".join(missing(replace(RULES, pool=replace(LIVE, opponents=opponents))))
    assert "rule" in said


def test_b_only_one_battle_is_out_at_a_time() -> None:
    save = progress.play(opened())
    melee_rolled = melee.roll_next(save, LIVE, PRICES, Setup(1, "hard"))
    with pytest.raises(ValueError, match="Crucible"):
        _ = melee.start(melee_rolled)
    out = melee.start(melee.roll_next(opened(), LIVE, PRICES, Setup(1, "hard")))
    with pytest.raises(ValueError, match="Grand Melee"):
        _ = progress.play(out)


def test_c_the_item_takes_the_easiest_difficulty_that_was_played() -> None:
    save = opened()
    for difficulty in ("extreme", "easiest", "extreme", "extreme", "extreme"):
        save = progress.play(save)
        assert save.run
        save, paid = progress.settle(save, melee.Result(save.run.mark, won=True, difficulty=difficulty), RULES)
        if save.run:
            save = progress.pick(save, save.run.stage, 0)
    assert paid[-1].item
    assert paid[-1].item.difficulty == "easiest"


def test_d_a_boon_that_every_later_battle_has_is_no_card() -> None:
    shown = progress.play(opened())
    assert shown.run
    dealt, _ = progress.settle(shown, melee.Result(shown.run.mark, won=True), RULES)
    assert dealt.run
    had = next(c.boon for c in dealt.run.cards if c.boon)
    battles = tuple(replace(b, boons=(had,)) for b in shown.run.battles)
    save = replace(shown, run=replace(shown.run, battles=battles))
    assert save.run
    save, _ = progress.settle(save, melee.Result(save.run.mark, won=True), RULES)
    assert save.run
    assert had.id not in [c.boon.id for c in save.run.cards if c.boon]


def test_a_run_without_enough_civilizations_can_be_left_and_stays_due() -> None:
    save = opened()
    assert save.run
    assert progress.withdraw(save, RULES) == save
    left = progress.withdraw(save, without(civs=tuple(o.civ for o in LIVE.opponents)))
    assert left.run is None
    assert left.runs == save.runs


def test_more_than_one_loss_can_end_a_run() -> None:
    rules = replace(RULES, run=replace(RULES.run, losses_to_end=2))
    save = progress.play(opened(rules=rules))
    assert save.run
    save, _ = progress.settle(save, melee.Result(save.run.mark, won=False), rules)
    assert save.run
    save = progress.play(save)
    assert save.run
    save, _ = progress.settle(save, melee.Result(save.run.mark, won=False), rules)
    assert save.run is None


def test_a_battle_that_the_game_never_ends_can_be_given_up() -> None:
    save = progress.drop(progress.play(opened()))
    assert save.run
    assert melee.start(melee.roll_next(save, LIVE, PRICES, Setup(1, "hard"))).playing


def test_2_no_walls_takes_every_wall_and_gate() -> None:
    effect = next(m for m in pool.load().modifiers if m.id == "no_walls").effects[0]
    walls = {n for name, numbers in CATALOGUE.things.items() if "Wall" in name or "Gate" in name for n in numbers}
    assert walls <= set(numbers_of(CATALOGUE, effect))
