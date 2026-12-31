"""What the page of a run says around a pick, and after an item was claimed."""

from dataclasses import replace
from pathlib import Path

from run_rules import opened
from test_run_screen import table

from crucible.melee.model import Chosen, Item
from crucible.melee.save import Save
from crucible.run.wild import TRADE_IN


def _boon(key: str) -> Chosen:
    return Chosen(key, key, 1, 0)


def test_after_an_item_the_next_run_that_is_due_is_there(tmp_path: Path) -> None:
    prizes = (Item(1, "hard", 3), Item(2, "hard", 3))
    _, run = table(tmp_path, replace(Save(runs=1), prizes=prizes))
    _ = run.page()
    after = run.claim(0)
    assert after.theme
    assert "No run is waiting" not in after.said


def test_what_trade_in_took_is_said_on_the_next_pick_only(tmp_path: Path) -> None:
    save = opened()
    assert save.run
    held = (_boon("quick_masons"),)
    offer = (_boon(TRADE_IN),)
    _, run = table(tmp_path, replace(save, run=replace(save.run, stage=1, picks=held, cards=offer)))
    first = run.page()
    told = run.pick(first.offer_number, 0)
    assert "Trade-In took" in told.offer_note
    later = run.pick(told.offer_number, 0)
    assert later.offer
    assert "Trade-In took" not in later.offer_note


def test_a_pick_before_the_first_battle_is_titled_so(tmp_path: Path) -> None:
    save = opened()
    assert save.run
    _, run = table(tmp_path, replace(save, run=replace(save.run, cards=(_boon("quick_masons"),))))
    assert run.page().offer_title == "Before battle I: pick a boon"
