"""What the accepted achievements of a save give, in a battle and in the menus."""

from dataclasses import replace
from pathlib import Path

from feat_battles import fought, save_of
from melee_battles import PRICES, battle
from run_rules import RULES, due, won
from test_melee_save import played

from crucible.achievements import held
from crucible.achievements.book import achievements
from crucible.achievements.buffs import bonus
from crucible.civs.load import load
from crucible.give.commands import commands
from crucible.melee import glory, progress, save_file
from crucible.melee.save import Save
from crucible.melee.yours import Yours
from crucible.mixing.have import have
from crucible.mixing.model import Mixing
from crucible.run import progress as run_progress
from crucible.saves import transfer
from crucible.screen.store import glory_store


def with_achieved(*names: str) -> Save:
    return Save(accepted=names)


def test_some_act_in_the_menus() -> None:
    found = bonus(with_achieved("true_colours", "three_banners", "patchwork"))
    assert (found.boons, found.crowns, found.swaps) == (1, 1, 1)


def test_two_that_go_into_one_upgrade_add_up() -> None:
    found = bonus(with_achieved("untouched", "unbroken"))
    assert found.upgrades == {"granary": 250}


def test_every_buff_of_a_battle_can_be_written_for_the_game() -> None:
    every = bonus(with_achieved(*(each.id for each in achievements())))
    assert [command for each in every.effects for command in commands(load(), each)]
    assert set(every.upgrades) <= set(glory.upgrades())
    for name, more in every.upgrades.items():
        made = [c for each in glory.upgrades()[name].effects(0, more) for c in commands(load(), each)]
        assert made, name


def test_an_upgrade_of_a_buff_reaches_the_battle_and_the_value_the_store_shows() -> None:
    food = glory.upgrades()["granary"]
    assert food.effects(0, 50)[0].value == 50
    assert food.effects(1, 50)[0].value == food.total(1) + 50
    assert food.said(1, 50) != food.said(1)
    assert str(food.base + food.total(1) + 50) in food.said(1, 50)


def test_the_store_and_the_battle_count_a_buff() -> None:
    plain = Save(purse={"glory": 0}, upgrades={"granary": 1})
    more = replace(plain, accepted=("untouched",))
    values = [next(u for u in glory_store(each).upgrades if u.id == "granary").now for each in (plain, more)]
    assert values[0] != values[1]
    assert len(glory.with_upgrades(Yours(), more).commands) >= len(glory.with_upgrades(Yours(), plain).commands)
    assert glory.with_upgrades(Yours(), more).commands != glory.with_upgrades(Yours(), plain).commands


def test_a_piece_swap_more_opens_one_civilisation_bonus() -> None:
    every = frozenset({"Britons"})
    before, after = have(Mixing(), every), have(Mixing(), every, more_swaps=1)
    assert after.swaps == before.swaps + 1
    assert "bonus" in after.places - before.places


def test_a_result_gives_no_buff_before_it_is_accepted() -> None:
    save, result = played(replace(Save(), mixing=Mixing()))
    assert save.playing
    once, _ = progress.settle(save, result, PRICES)
    two = len(save.playing.enemies) >= 2
    assert once.accepted == ()
    assert ("two_fronts" in {each.id for each in held.due(once)}) == two


def test_the_battles_of_a_run_are_kept_apart_and_its_last_is_marked() -> None:
    save = run_progress.open_run(due(), RULES, 1)
    while save.run:
        save = won(save)
    assert save.battles == ()
    assert [each.cleared for each in save.run_battles] == [False] * (len(save.run_battles) - 1) + [True]
    assert len({each.run for each in save.run_battles}) == 1
    assert all(each.taken.civ and each.taken.map for each in save.run_battles)
    assert "first_crown" in {each.id for each in held.due(save)}


def test_a_finished_run_pays_the_crown_more_and_offers_the_boon_more() -> None:
    plain = run_progress.open_run(due(), RULES, 1)
    more = run_progress.open_run(replace(due(), accepted=("true_colours", "three_banners")), RULES, 1)
    first, second = won(plain), won(more)
    assert first.run
    assert second.run
    assert len(won_cards(more)) == len(won_cards(plain)) + 1
    while first.run:
        first = won(first)
    while second.run:
        second = won(second)
    assert second.purse["crowns"] == first.purse["crowns"] + 1


def won_cards(save: Save) -> tuple[object, ...]:
    """Give the cards that wait after the first win of a run."""
    save = run_progress.play(save, RULES)
    assert save.run
    save, _ = run_progress.settle(save, progress.Result(save.run.mark, won=True), RULES)
    assert save.run
    return save.run.cards


def test_what_was_kept_stays_in_the_file_and_through_an_export(tmp_path: Path) -> None:
    save = replace(save_of(fought(rolled=battle(enemies=2))), accepted=("two_fronts",))
    save = replace(save, run_battles=(replace(save.battles[0], run=4, cleared=True),))
    save_file.write(save, tmp_path / "save")
    assert save_file.read(tmp_path / "save").save == save
    assert transfer.read(transfer.export(save)) == save
