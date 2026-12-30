"""Playing a run: a pick after each win, one loss ends it, and nothing is paid or used up twice."""

from dataclasses import replace
from pathlib import Path

import pytest
from mixing_proofs import proven
from run_rules import RULES, opened, shipped, won

from crucible.melee import save_file
from crucible.melee.battle_of import battle_of
from crucible.melee.pay import won as melee_pay
from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.melee.yours import yours
from crucible.mixing import civs
from crucible.mixing.model import Mixing
from crucible.run import progress
from crucible.run.rules import Rules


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
        assert save.purse["glory"] > 0
        assert (save.won, save.wins, save.potential_max) == (0, 0, 0)  # the Grand Melee counts its own wins


def test_one_loss_ends_the_run_and_keeps_what_was_won() -> None:
    save = won(won(opened()))
    before = save.purse["glory"]
    save = progress.play(save)
    after, _ = progress.settle(save, Result(mark(save), won=False), RULES)
    assert after.run is None
    assert after.runs == 0
    assert after.purse["glory"] == before  # given up without a fight


def test_a_result_counts_once_and_only_for_the_last_load() -> None:
    first = progress.play(opened())
    again = progress.play(first)
    assert mark(again) != mark(first)
    assert progress.settle(again, Result(mark(first), won=False), RULES) == (again, [])
    once, paid = progress.settle(again, Result(mark(again), won=True), RULES)
    assert paid
    assert progress.settle(once, Result(mark(again), won=True), RULES) == (once, [])


def test_without_a_result_nothing_is_lost(tmp_path: Path) -> None:
    save = progress.play(won(opened()))
    save_file.write(save, tmp_path / "save.json")
    read = save_file.read(tmp_path / "save.json")
    assert read.save == save
    assert read.said == ""


def test_a_run_battle_pays_part_of_the_melee_and_picks_never_change_it() -> None:
    save = won(opened())
    assert save.run
    full = next(r for r in melee_pay(save.run.battles[1], RULES.prices) if r.kind == "glory")
    save = progress.play(save)
    _, paid = progress.settle(save, Result(mark(save), won=True), RULES)
    assert next(r for r in paid if r.kind == "glory").amount == full.amount * RULES.run.pay_percent // 100


def test_the_next_battle_waits_for_the_pick() -> None:
    save = progress.play(opened())
    save, _ = progress.settle(save, Result(mark(save), won=True), RULES)
    assert save.run
    assert len(save.run.cards) == RULES.run.cards
    with pytest.raises(ValueError, match="card"):
        _ = progress.play(save)
    assert progress.pick(save, 0, 0) == save  # of another stage
    picked = progress.pick(save, 1, 0)
    assert progress.pick(picked, 1, 1) == picked


def test_a_picked_boon_goes_into_every_later_battle_once() -> None:
    save = won(opened())
    assert save.run
    boon = save.run.picks[0].boon
    assert boon
    for _ in range(3):
        found = progress.as_played(save, RULES)[0]
        assert [b.id for b in found.boons].count(boon.id) == 1
        save = won(save)


def test_every_card_and_every_battle_can_be_given_to_the_game(pieces: Rules) -> None:
    pieces = shipped(pieces)
    seen: set[str] = set()
    ruled = 0
    for seed in range(8):
        save = opened(seed, pieces)
        while save.run:
            found, mine, _changes = progress.as_played(save, pieces)
            players = battle_of(found, pieces.pool, 1, mine).players
            takes = any(each.id.startswith("no_") for each in found.globals)
            assert all(any(e.do in ("forbid", "no_woods") for e in player.effects) is takes for player in players)
            ruled += takes
            save = progress.play(save)
            save, _ = progress.settle(save, Result(mark(save), won=True), pieces)
            if save.run:
                seen |= {"boon" if card.boon else "piece" for card in save.run.cards}
                assert any(card.boon for card in save.run.cards)
                # The last card, so that pieces are picked too.
                save = progress.pick(save, save.run.stage, len(save.run.cards) - 1)
    assert seen == {"boon", "piece"}
    assert ruled == 8 * 2


def test_picks_hold_for_this_run_only(pieces: Rules) -> None:
    assert pieces.stock
    mine = civs.create(opened(2, pieces), pieces.stock, pieces.mixing, "Britons")
    save = mine
    for _ in range(3):
        save = progress.play(save)
        save, _ = progress.settle(save, Result(mark(save), won=True), pieces)
        assert save.run
        piece = next((n for n, card in enumerate(save.run.cards) if card.piece), 0)
        save = progress.pick(save, save.run.stage, piece)
    assert save.run
    assert save.run.picks
    assert save.run.mixing != mine.mixing
    assert save.mixing == mine.mixing


def test_every_pick_of_a_run_has_three_cards() -> None:
    for seed in range(10):
        save = opened(seed)
        for _ in range(4):
            save = progress.play(save)
            save, _ = progress.settle(save, Result(mark(save), won=True), RULES)
            assert save.run
            assert len(save.run.cards) == 3
            save = progress.pick(save, save.run.stage, 0)


def test_a_run_with_nothing_mixed_is_played_with_the_civilization_of_the_game(pieces: Rules) -> None:
    save = progress.play(replace(opened(1, pieces), mixing=Mixing(civ="Maya")))
    assert save.run
    mixing = save.run.mixing
    assert yours(mixing, pieces.stock).civ == "Maya"
