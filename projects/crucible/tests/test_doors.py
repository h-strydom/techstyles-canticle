"""Every door of the shop, of Your Civs and of the run dialog answers, through the real table behind the window.

The tests of the pages give them a made-up door, so only here is it seen that a door can hang or fail by itself.
"""

from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from threading import Thread

import pytest
from melee_battles import POOL_FILE
from run_rules import RULES

from crucible import window
from crucible.melee import save_file
from crucible.mixing.model import Mixing
from crucible.run.rules import Rules
from crucible.screen import start

_SECONDS = 20  # a door that waits for a lock that it holds never comes back


def answer(door: Callable[[], object]) -> object:
    """Ask through a door, and give up on one that does not come back."""
    found: list[object] = []

    def ask() -> None:
        try:
            found.append(door())
        except ValueError as error:  # the page tells a refusal
            found.append(str(error))

    thread = Thread(target=ask, daemon=True)
    thread.start()
    thread.join(_SECONDS)
    assert not thread.is_alive(), "the door never came back"
    assert found, "the door failed: see the warning of the thread"
    return found[0]


@pytest.fixture
def table(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> window.Table:
    """Open a save with Crowns, two civilizations, a Glory upgrade and a run that waits."""

    def made_up(*_given: object, **_named: object) -> Rules:
        return RULES

    monkeypatch.setattr(start, "Rules", made_up)  # the made-up themes of the tests fill a run
    _ = start.desk(None, tmp_path, POOL_FILE).new_game()
    saved = next(tmp_path.rglob("*.json"))
    upgrades = {"second_thoughts": 1, "granary": 1, "lives": 1, "swaps": 1, "civ_bonuses": 1, "unique_techs": 5}
    read = save_file.read(saved).save
    assert read
    save = replace(read, purse={"crowns": 30}, upgrades=upgrades, runs=1)
    save_file.write(replace(save, mixing=Mixing(unlocked=("Franks",))), saved)
    found = window.Table(start.desk(None, tmp_path, POOL_FILE))
    _ = found.open(saved.stem)
    return found


def test_the_doors_of_the_shop_answer(table: window.Table) -> None:
    for door in (table.store, table.glory_store, table.crown_shop, lambda: table.opened("store", "crown_shop")):
        _ = answer(door)
    for upgrade in ("lives", "lives", "lives", "no_such_upgrade"):  # bought, and then refused
        _ = answer(lambda upgrade=upgrade: table.buy_crown(upgrade))
    for _times in range(2):  # paid back, and then refused
        _ = answer(table.refund)


def test_the_doors_of_your_civs_answer(table: window.Table) -> None:
    _ = answer(table.your_civs)
    _ = answer(lambda: table.choose_civ("Franks"))
    _ = answer(lambda: table.choose_civ("Britons"))
    for place in ("britons/longbowman", "britons/yeomen", "britons/shepherds"):
        _ = answer(lambda place=place: table.options(place))
        _ = answer(lambda place=place: table.swap(place, place))
        _ = answer(lambda place=place: table.twice(place))
        _ = answer(lambda place=place: table.set_age(place, "castle"))
        _ = answer(lambda place=place: table.set_version(place, "normal"))
        _ = answer(lambda place=place: table.improve(place))
    _ = answer(lambda: table.lost_art(""))
    _ = answer(table.screen)


def test_the_doors_of_the_run_answer(table: window.Table) -> None:
    _ = answer(table.run_page)
    _ = answer(lambda: table.run_difficulty(1))
    _ = answer(lambda: table.run_crown("swaps", "1"))
    _ = answer(lambda: table.run_pick(0, 0))
    _ = answer(lambda: table.run_claim(0))
