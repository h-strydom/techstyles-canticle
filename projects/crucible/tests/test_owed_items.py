"""An item that 1214 paid before there were items is owed: it stays, and is drawn once when items are offered.

`data/save_1214.json` was written by the code of 1214: two won battles, which paid four items.
"""

from dataclasses import replace
from itertools import count
from pathlib import Path

from melee_battles import PRICES
from test_melee_save import rolled
from test_screen import DUELS, FRANKS

from crucible.melee import items, progress, save_file
from crucible.melee.items import Item
from crucible.melee.save import Save
from crucible.saves import transfer
from crucible.saves.shelf import Shelf
from crucible.screen import shown, start
from crucible.screen.board import Cards
from crucible.screen.desk import Desk
from crucible.screen.melee import Melee
from crucible.session import Session

DATA = Path(__file__).parent / "data"
LIST = items.load().items


def old() -> Save:
    return save_file.parse((DATA / "save_1214.json").read_bytes())


def desk_with(folder: Path, offered: tuple[Item, ...]) -> Desk:
    def table(path: Path) -> Melee:
        given = count(1)
        return Melee(Session(None), FRANKS, DUELS, path, draw=lambda: next(given), items=offered)

    return Desk(Shelf(folder), table, shown.Rows(Cards(FRANKS, PRICES), None))


def opened(folder: Path, save: Save, offered: tuple[Item, ...]) -> Melee:
    name = Shelf(folder).add(save)
    desk = desk_with(folder, offered)
    assert desk.open(name).opened
    return desk.table()


def test_while_no_item_is_offered_the_items_stay_as_they_are(tmp_path: Path) -> None:
    before = old()
    table = opened(tmp_path, before, ())
    after = table.kept()
    assert (after.items, after.battles, after.purse, after.owned) == (before.items, before.battles, before.purse, {})
    said = [past.items for past in table.history().battles]
    assert said
    assert all(said), said  # each battle still says that it paid an item


def test_each_is_drawn_once_and_belongs_to_the_player(tmp_path: Path) -> None:
    before = old()
    table = opened(tmp_path / "a", before, LIST)
    after = table.kept()
    assert len(after.items) == len(before.items)
    assert all(each.id in after.owned for each in after.items)
    assert after.purse == before.purse
    names = items.by_name(items.load())
    for battle, past in zip(after.battles, reversed(table.history().battles), strict=True):
        assert [names[paid.item.id].name in past.items for paid in battle.paid if paid.item] == [True, True]
    # A second opening, and an export and an import, draw nothing more.
    again = opened(tmp_path / "b", transfer.read(transfer.export(after)), LIST).kept()
    assert (again.items, again.owned) == (after.items, after.owned)
    # An export from before the draw draws the same.
    early = opened(tmp_path / "c", transfer.read(transfer.export(before)), LIST).kept()
    assert (early.items, early.owned) == (after.items, after.owned)


def test_with_few_items_on_offer_they_stay_owed(tmp_path: Path) -> None:
    # Sure draws would pile onto the few, and make Legendaries of them.
    before = old()
    assert opened(tmp_path / "a", before, LIST[:2]).kept().items == before.items
    enough = items.load().rules.owed_from
    assert opened(tmp_path / "b", before, LIST[: enough - 1]).kept().items == before.items
    assert all(each.id for each in opened(tmp_path / "c", before, LIST[:enough]).kept().items)


def test_an_item_that_nothing_can_take_stays_owed_and_pays_no_shards(tmp_path: Path) -> None:
    offered = LIST[: items.load().rules.owed_from]
    before = replace(old(), owned={each.id: each.versions[-1] for each in offered})
    after = opened(tmp_path, before, offered).kept()
    assert (after.items, after.purse, after.owned) == (before.items, before.purse, before.owned)


def test_the_player_is_told_once_which_items_came(tmp_path: Path) -> None:
    table = opened(tmp_path, old(), LIST)
    said = table.match()
    names = items.by_name(items.load())
    assert [each.name for each in said.paid] == [names[each.id].name for each in table.kept().items]
    assert table.match() == said  # until it is answered
    assert table.seen().state == "none"
    assert table.match().state == "none"
    again = desk_with(tmp_path, LIST)
    assert again.open(Shelf(tmp_path).names()[0]).opened
    assert again.table().match().state == "none"


def test_a_battle_that_is_out_is_told_of_first(tmp_path: Path) -> None:
    table = opened(tmp_path, progress.start(rolled(old(), 9)), LIST)
    assert table.match().state != "owed"  # another save asks this to learn whether the game is free


def test_the_program_offers_nothing_unproven_to_an_owed_item(tmp_path: Path) -> None:
    name = Shelf(tmp_path).add(old())
    desk = start.desk(None, tmp_path)
    assert desk.open(name).opened
    offered = items.offered(items.load(), start.results_folder())
    assert all(bool(each.id) == bool(offered) for each in desk.table().kept().items)
