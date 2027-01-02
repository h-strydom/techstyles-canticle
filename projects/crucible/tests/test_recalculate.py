"""Recalculate: everything that was bought comes back, and nothing that was earned is lost or paid twice."""

from dataclasses import replace
from pathlib import Path

from melee_battles import PRICES, battle
from test_screen import saved, table

from crucible.achievements.held import accept, due
from crucible.feats import pay
from crucible.feats.counts import civ_wins
from crucible.melee import crown, progress, save_file
from crucible.melee.recalculate import recalculated
from crucible.melee.save import Save
from crucible.mixing.model import Mixing
from crucible.screen.melee import Melee


def won(times: int = 3) -> Save:
    save = Save(potential_max=3)
    for number in range(times):
        save = progress.start(replace(save, current=battle(difficulty="hard", number=number + 1)))
        save, _ = progress.settle(save, progress.Result(save.mark, won=True, defeated=(True,)), PRICES)
    return save


def claimed(save: Save) -> Save:
    """Click everything that waits."""
    for one in due(save):
        save = accept(save, one.id)
    for each in pay.standing(save, sorted(civ_wins(save))):
        save = pay.claim(save, each.feat.id)
    return save


def spender() -> Save:
    """Give a save that claimed all, and then bought two levels and a civilization."""
    save = claimed(won())
    upgrades = {"growing_realm": 2}
    left = save.purse["glory"] - crown.spent(replace(save, upgrades=upgrades))
    return replace(save, upgrades=upgrades, purse={**save.purse, "glory": left}, mixing=Mixing(unlocked=("Goths",)))


def test_what_was_bought_comes_back_once_all_is_claimed_again() -> None:
    save = spender()
    after = recalculated(save)
    assert dict(after.upgrades) == {}
    assert after.mixing.unlocked == ()
    assert after.purse.get("glory", 0) < claimed(won()).purse["glory"]
    assert dict(claimed(after).purse) == dict(claimed(won()).purse)


def test_progress_stays() -> None:
    save = spender()
    after = recalculated(save)
    assert (after.battles, after.potential_max, after.won) == (save.battles, save.potential_max, save.won)
    assert after.owned.keys() == save.owned.keys()


def test_a_second_time_pays_nothing_more() -> None:
    once = recalculated(spender())
    assert recalculated(once) == once


def test_every_feat_and_achievement_waits_for_its_click_again() -> None:
    before = spender()
    assert not due(before)
    after = recalculated(before)
    assert {one.id for one in due(after)} == set(before.accepted)
    waits = {each.feat.id for each in pay.standing(after, sorted(civ_wins(after))) if each.due}
    assert waits == set(before.feats_paid)


def again(folder: Path, version: str) -> Melee:
    return table(folder, version=version)


def test_each_version_asks_once_and_no_leaves_the_save(tmp_path: Path) -> None:
    save_file.write(spender(), tmp_path / "save.json")
    melee = again(tmp_path, "2-b")
    assert melee.screen().recalculate
    assert not melee.recalculate("no").recalculate
    assert saved(tmp_path).upgrades == {"growing_realm": 2}
    assert not again(tmp_path, "2-b").screen().recalculate
    assert again(tmp_path, "3-c").screen().recalculate
    assert not again(tmp_path, "3-c").recalculate("yes").recalculate
    assert saved(tmp_path).upgrades == {}


def test_a_new_save_and_a_battle_that_is_out_are_not_asked(tmp_path: Path) -> None:
    assert not again(tmp_path, "2-b").screen().recalculate
    save = progress.start(replace(spender(), current=battle()))
    save_file.write(save, tmp_path / "save.json")
    assert not again(tmp_path, "2-b").screen().recalculate
