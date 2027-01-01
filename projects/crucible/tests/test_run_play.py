"""Playing a run: a pick after each win, one loss ends it, and nothing is paid or used up twice."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import PRICES
from mixing_proofs import proven
from run_rules import RULES, opened, won

from crucible.civs.model import Effect
from crucible.give.model import Change, Gift
from crucible.melee import items, save_file
from crucible.melee import progress as melee_progress
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Enemy, Setup
from crucible.melee.pay import won as melee_pay
from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.melee.yours import Yours, yours
from crucible.mixing.model import Mixing
from crucible.run import progress
from crucible.run.rules import Rules
from crucible.scenario_gifts import given


@pytest.fixture(scope="module")
def pieces(tmp_path_factory: pytest.TempPathFactory) -> Rules:
    return replace(RULES, stock=proven(tmp_path_factory.mktemp("repository")))


def mark(save: Save) -> int:
    assert save.run
    return save.run.mark


def cleared(rules: Rules, seed: int) -> Save:
    save = opened(seed, rules)
    for _ in range(5):
        save = won(save, rules)
    return save


def test_five_wins_clear_the_run_and_use_it_up() -> None:
    for seed in range(20):
        save = cleared(RULES, seed)
        assert save.run is None
        assert save.runs == 0
        assert save.items
        assert save.items[-1].id in save.owned
        assert save.purse["glory"] > 0
        assert (save.won, save.wins, save.potential_max) == (0, 0, 0)  # the Grand Melee counts its own wins


def test_one_loss_ends_the_run_and_keeps_what_was_won() -> None:
    save = won(won(opened()))
    before = save.purse["glory"]
    save = progress.play(save, RULES)
    after, _ = progress.settle(save, Result(mark(save), won=False), RULES)
    assert after.run is None
    assert after.runs == 0
    assert after.purse["glory"] == before  # given up without a fight


def test_a_result_counts_once_and_only_for_the_last_load() -> None:
    first = progress.play(opened(), RULES)
    again = progress.play(first, RULES)
    assert mark(again) != mark(first)
    assert progress.settle(again, Result(mark(first), won=False), RULES) == (again, [])
    once, paid = progress.settle(again, Result(mark(again), won=True), RULES)
    assert paid
    assert progress.settle(once, Result(mark(again), won=True), RULES) == (once, [])


def test_without_a_result_nothing_is_lost(tmp_path: Path) -> None:
    save = progress.play(won(opened()), RULES)
    save_file.write(save, tmp_path / "save.json")
    read = save_file.read(tmp_path / "save.json")
    assert read.save == save
    assert read.said == ""


def test_a_run_battle_pays_part_of_the_melee_and_picks_never_change_it() -> None:
    save = won(opened())
    assert save.run
    full = [each for each in melee_pay(save.run.battles[1], RULES.prices) if not each.item]
    save = progress.play(save, RULES)
    _, paid = progress.settle(save, Result(mark(save), won=True), RULES)
    share = [(each.kind, max(1, each.amount * RULES.run.pay_percent // 100)) for each in full]
    assert [(each.kind, each.amount) for each in paid if not each.item] == share


def test_the_next_battle_waits_for_the_pick() -> None:
    save = progress.play(opened(), RULES)
    save, _ = progress.settle(save, Result(mark(save), won=True), RULES)
    assert save.run
    assert len(save.run.cards) == 3
    with pytest.raises(ValueError, match="card"):
        _ = progress.play(save, RULES)
    assert progress.pick(save, 0, 0, RULES) == save  # of another stage
    picked = progress.pick(save, 1, 0, RULES)
    assert progress.pick(picked, 1, 1, RULES) == picked


def test_a_picked_boon_goes_into_every_later_battle_once() -> None:
    save = won(opened())
    assert save.run
    boon = save.run.picks[0]
    for _ in range(3):
        found = progress.as_played(save, RULES)[0]
        assert [b.id for b in found.boons].count(boon.id) == 1
        save = won(save)


def test_every_card_and_every_battle_can_be_given_to_the_game(pieces: Rules) -> None:
    for seed in range(8):
        save = opened(seed, pieces)
        while save.run:
            found, mine, _changes = progress.as_played(save, pieces)
            assert battle_of(found, pieces.pool, 1, mine).players
            save = progress.play(save, pieces)
            save, _ = progress.settle(save, Result(mark(save), won=True), pieces)
            while save.run and save.run.cards:
                # The last card, so that other boons are picked than the first ones.
                save = progress.pick(save, save.run.stage, len(save.run.cards) - 1, pieces)


def test_every_pick_of_a_run_has_three_cards() -> None:
    for seed in range(10):
        save = opened(seed)
        for _ in range(4):
            save = progress.play(save, RULES)
            save, _ = progress.settle(save, Result(mark(save), won=True), RULES)
            assert save.run
            assert len(save.run.cards) == 3
            save = progress.pick(save, save.run.stage, 0, RULES)


def test_a_run_with_nothing_mixed_is_played_with_the_civilization_of_the_game(pieces: Rules) -> None:
    save = progress.play(replace(opened(1, pieces), mixing=Mixing(civ="Maya")), pieces)
    assert save.run
    mixing = save.run.mixing
    assert yours(mixing, pieces.stock).civ == "Maya"


def test_the_items_that_you_wear_go_into_the_run_and_are_fixed_when_it_starts() -> None:
    listed = next(each for each in RULES.items if items.effects_at(each, each.versions[0]))
    worn = replace(opened(1), owned={listed.id: listed.versions[0]}, worn=(listed.id,))

    started = progress.play(worn, RULES)
    taken_off = replace(started, worn=())

    wanted = items.effects_at(listed, listed.versions[0])
    assert progress.as_played(worn, RULES)[1].effects == wanted
    assert progress.as_played(taken_off, RULES)[1].effects == wanted


def test_two_sources_of_a_start_gift_add_up_once_each() -> None:
    gift = Effect("start_units", on=("Militia",), value=2)
    rolled = opened(1).run
    assert rolled
    battle = replace(rolled.battles[0], boons=(), globals=(), enemies=(Enemy("Franks"),))

    def militia(*effects: Effect) -> int:
        found = battle_of(battle, RULES.pool, 1, Yours("Britons", effects=effects))
        given_to_you = given(found, found.field())[0][1]
        return sum(each.count for each in given_to_you if isinstance(each, Gift))

    assert militia(gift, Effect("start_units", on=("Militia",), value=3)) == 5


def test_the_cap_holds_over_all_that_lowers_a_price_of_yours() -> None:
    cheaper = Effect("times", stat="food_cost", on=("Militia",), value=0.3)
    rolled = opened(1).run
    assert rolled
    battle = replace(rolled.battles[0], boons=(), globals=(), enemies=(Enemy("Franks"),))
    found = battle_of(battle, RULES.pool, 1, Yours("Britons", effects=(cheaper, cheaper)))

    left: dict[int, float] = {}
    for each in given(found, found.field())[0][1]:
        if isinstance(each, Change):
            left[each.target] = left.get(each.target, 1.0) * each.value

    assert left
    assert min(left.values()) == pytest.approx(0.2)


def test_the_boons_of_a_run_do_nothing_in_the_grand_melee() -> None:
    save = progress.play(opened(1), RULES)
    save, _ = progress.settle(save, Result(mark(save), won=True), RULES)
    assert save.run
    picked = progress.pick(save, save.run.stage, 0, RULES)

    setup = Setup(seed=7, difficulty="hard")
    assert melee_progress.roll_next(picked, RULES.pool, PRICES, setup) == replace(
        melee_progress.roll_next(save, RULES.pool, PRICES, setup), run=picked.run
    )
