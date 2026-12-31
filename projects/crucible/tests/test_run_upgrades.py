"""The Crown upgrades of a run. All are at level 0 today, and the Crown Shop raises them."""

from dataclasses import replace
from pathlib import Path

import pytest
from run_rules import RULES, opened, won

from crucible.melee import items, save_file
from crucible.melee.model import Kind
from crucible.melee.pay import won as melee_pay
from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.run import crown, progress
from crucible.screen import run_crown
from crucible.screen.run import NUMERALS


def _with(**levels: int) -> Save:
    return progress.open_run(Save(runs=1, upgrades=levels), RULES, 1)


def _curses(save: Save) -> set[str]:
    assert save.run
    return {curse.id for battle in save.run.battles for enemy in battle.enemies for curse in enemy.curses}


def _kept(save: Save, folder: Path) -> Save:
    save_file.write(save, folder / "save.json")
    read = save_file.read(folder / "save.json").save
    assert read == save
    return save


def test_without_an_upgrade_nothing_of_it_can_be_done() -> None:
    save = opened()
    curse = sorted(_curses(opened(1)))[0]
    for call in (
        lambda: crown.swap(save, RULES, 0),
        lambda: crown.retheme(save, RULES),
        lambda: crown.strike(save, RULES, curse),
        lambda: crown.ban(save, RULES, "cheap_monks"),
        lambda: crown.first_boon(save, RULES, "cheap_monks"),
        lambda: crown.all_in(save, RULES, 0),
    ):
        with pytest.raises(ValueError, match="upgrade"):
            _ = call()


@pytest.mark.parametrize(("level", "maps"), [(1, 1), (2, 2), (3, 5)])
def test_one_two_or_five_maps_can_be_swapped(tmp_path: Path, level: int, maps: int) -> None:
    save = _with(swaps=level)
    for place in range(maps):
        assert save.run
        before = save.run.battles
        save = _kept(crown.swap(save, RULES, place), tmp_path)
        assert save.run
        after = save.run.battles
        assert after[place].seed != before[place].seed
        assert replace(after[place], seed=before[place].seed) == before[place]
        assert [b for n, b in enumerate(after) if n != place] == [b for n, b in enumerate(before) if n != place]
    with pytest.raises(ValueError, match="upgrade"):
        _ = crown.swap(save, RULES, 0)


def test_one_other_theme_can_be_rolled(tmp_path: Path) -> None:
    save = _with(retheme=1)
    assert save.run
    other = _kept(crown.retheme(save, RULES), tmp_path)
    assert other.run
    assert other.run.theme != save.run.theme
    assert other.runs == save.runs
    with pytest.raises(ValueError, match="upgrade"):
        _ = crown.retheme(other, RULES)


def test_a_struck_curse_leaves_every_battle() -> None:
    save = _with(strikes=2)
    first, second = sorted(_curses(save))[:2]
    struck = crown.strike(crown.strike(save, RULES, first), RULES, second)
    assert _curses(struck) == _curses(save) - {first, second}
    with pytest.raises(ValueError, match="upgrade"):
        _ = crown.strike(struck, RULES, sorted(_curses(struck))[0])


@pytest.mark.parametrize(("level", "shown"), [(0, 3), (1, 4), (2, 5)])
def test_a_win_offers_three_four_or_five_boons(tmp_path: Path, level: int, shown: int) -> None:
    save = progress.play(_with(boons_offered=level), RULES)
    assert save.run
    save, _ = progress.settle(save, Result(save.run.mark, won=True), RULES)
    assert save.run
    assert len({each.id for each in save.run.cards}) == shown
    kinds = {each.id: each.kind for each in RULES.pool.modifiers}
    assert {kinds[each.id] for each in save.run.cards} == {Kind.BOON}
    _ = _kept(save, tmp_path)


def test_banned_boons_are_never_offered(tmp_path: Path) -> None:
    banned = ("cheap_monks", "cheap_ages", "gift_ram")
    save = _with(bans=3, boons_offered=2)
    for each in banned:
        save = crown.ban(save, RULES, each)
    with pytest.raises(ValueError, match="upgrade"):
        _ = crown.ban(save, RULES, "gift_monk")
    save = _kept(save, tmp_path)
    for _ in range(4):
        save = progress.play(save, RULES)
        assert save.run
        save, _ = progress.settle(save, Result(save.run.mark, won=True), RULES)
        assert save.run
        assert not {each.id for each in save.run.cards} & set(banned)
        save = progress.pick(save, save.run.stage, 0, RULES)


def test_one_boon_of_any_before_the_first_battle() -> None:
    save = _with(first_boon=1)
    save = crown.first_boon(save, RULES, "gift_knight")
    save = crown.first_boon(save, RULES, "cheap_ages")  # changed before the start
    assert save.run
    assert [each.id for each in save.run.picks] == ["cheap_ages"]
    assert "cheap_ages" in {each.id for each in progress.as_played(save, RULES)[0].boons}
    with pytest.raises(ValueError, match="started"):
        _ = crown.first_boon(progress.play(save, RULES), RULES, "gift_knight")


@pytest.mark.parametrize(("level", "lives"), [(0, 0), (1, 1), (2, 2)])
def test_lives_are_the_losses_that_a_run_survives(level: int, lives: int) -> None:
    save = _with(lives=level)
    for _ in range(lives + 1):
        assert save.run
        save = progress.play(save, RULES)
        assert save.run
        save, _ = progress.settle(save, Result(save.run.mark, won=False), RULES)
    assert save.run is None


def _cleared(save: Save) -> Save:
    for _ in range(5):
        save = won(save)
    return save


@pytest.mark.parametrize(("level", "shown"), [(1, 2), (2, 3)])
def test_the_item_at_the_end_is_picked_from_several(tmp_path: Path, level: int, shown: int) -> None:
    save = _kept(_cleared(_with(items=level)), tmp_path)
    assert save.run is None
    assert len(set(save.prizes)) == shown
    had = len(save.items)
    with pytest.raises(ValueError, match="item"):
        _ = progress.open_run(replace(save, runs=1), RULES, 2)
    listed = replace(RULES, items=items.all_of(items.load()))
    taken = progress.claim(save, 1, listed)
    assert taken.items[-1].seed == save.prizes[1].seed
    assert taken.items[-1].id in taken.owned
    assert (len(taken.items), taken.prizes) == (had + 1, ())
    assert progress.claim(taken, 0, listed) == taken


def _fight(save: Save, difficulty: str) -> tuple[Save, int]:
    save = progress.play(save, RULES)
    assert save.run
    save, paid = progress.settle(save, Result(save.run.mark, won=True, difficulty=difficulty), RULES)
    return save, sum(each.amount for each in paid if not each.item and each.kind != "crowns")


def test_all_in_doubles_the_pay_of_one_battle_played_one_step_higher(tmp_path: Path) -> None:
    save = _kept(crown.all_in(_with(all_in=1), RULES, 0), tmp_path)
    assert save.run
    assert progress.as_played(save, RULES)[0].difficulty == "hard"
    assert save.run.battles[0].difficulty == "moderate"
    full = sum(
        max(1, each.amount * RULES.run.pay_percent // 100)
        for each in melee_pay(save.run.battles[0], RULES.prices)
        if not each.item
    )
    after, paid = _fight(save, "hard")
    assert paid == 2 * full
    assert after.run
    assert after.run.easiest == "moderate"
    after = progress.pick(after, 1, 0, RULES)
    assert progress.as_played(after, RULES)[0].difficulty == "moderate"  # never the whole run
    with pytest.raises(ValueError, match="one battle"):
        _ = crown.all_in(after, RULES, 1)


def test_all_in_played_lower_pays_once() -> None:
    save = crown.all_in(_with(all_in=1), RULES, 0)
    assert save.run
    assert _fight(save, "moderate")[1] == _fight(_with(), "moderate")[1]


def test_nothing_is_above_extreme() -> None:
    save = progress.set_difficulty(_with(all_in=1), "extreme")
    with pytest.raises(ValueError, match="higher"):
        _ = crown.all_in(save, RULES, 0)
    set_first = crown.all_in(_with(all_in=1), RULES, 0)
    raised = progress.set_difficulty(set_first, "extreme")
    assert raised.run
    assert raised.run.all_in == 0


def _lose(save: Save, difficulty: str) -> tuple[Save, int]:
    save = progress.play(save, RULES)
    assert save.run
    result = Result(save.run.mark, won=False, difficulty=difficulty, defeated=(True,))
    save, paid = progress.settle(save, result, RULES)
    return save, sum(each.amount for each in paid if not each.item and each.kind != "crowns")


def test_all_in_is_spent_once_its_battle_was_fought_and_lost_with_a_life_left(tmp_path: Path) -> None:
    save = crown.all_in(_with(all_in=1, lives=1), RULES, 0)
    once = _lose(_with(lives=1), "moderate")[1]

    after, paid = _lose(save, "hard")
    after = _kept(after, tmp_path)

    assert after.run
    assert after.run.stage == 0
    assert paid >= 2 * once  # that battle pays double, lost as well
    assert progress.as_played(after, RULES)[0].difficulty == "moderate"  # the same battle again, as dealt
    for place in (0, 1):
        with pytest.raises(ValueError, match="one battle"):
            _ = crown.all_in(after, RULES, place)
    assert not run_crown.actions(after.run, RULES, NUMERALS)


def test_all_in_does_not_leave_a_battle_that_is_out() -> None:
    save = progress.play(crown.all_in(_with(all_in=1), RULES, 0), RULES)

    with pytest.raises(ValueError, match="being fought"):
        _ = crown.all_in(save, RULES, 1)
    assert save.run
    assert not run_crown.actions(save.run, RULES, NUMERALS)


def test_the_dialog_says_on_which_battle_all_in_stands() -> None:
    save = crown.all_in(_with(all_in=1), RULES, 2)
    assert save.run

    found = next(each for each in run_crown.actions(save.run, RULES, NUMERALS) if each.id == "all_in")

    assert found.name == "All In on Battle III: x2 pay, one difficulty higher"
    assert found.left == 0  # nothing more to put it on; it can be moved
