"""The player chooses which of the versions that he has stands, in each civilization for itself."""

from dataclasses import replace
from pathlib import Path

import pytest
from mixing_proofs import proven
from test_your_civs_screen import opened

from crucible.complexity.levels import Levels
from crucible.melee import save_file
from crucible.melee.save import Save
from crucible.mixing import change, facts, limits
from crucible.mixing.have import Have
from crucible.mixing.model import Mix, Mixing, Swap
from crucible.mixing.places import standing
from crucible.mixing.stock import Stock
from crucible.run.model import Card
from crucible.run.picks import taken

SHEPHERDS, FORAGERS = "britons/shepherds", "franks/foragers"
MINE = Have(frozenset({"Britons", "Franks"}), Levels(civ_bonuses=1))
FACTS = facts.load()
RAISED = Mixing(raised={SHEPHERDS: "improved"})
BORROWED = Mixing(mixes=(Mix("Britons", (Swap(SHEPHERDS, FORAGERS),)),))


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def barely(stock: Stock) -> Stock:
    """Give the Britons just the room for the borrowed bonus in Normal."""
    prices = stock.prices
    return replace(stock, prices=replace(prices, rooms={**prices.rooms, "Britons": prices.costs[FORAGERS]}))


def version(stock: Stock, mixing: Mixing, civ: str, base: str) -> str:
    return next(each.version for each in standing(stock, mixing, mixing.of(civ)) if each.own.key == base)


def test_raising_a_piece_changes_no_civilization_by_itself(made_up: Stock) -> None:
    borrowed = Mixing(mixes=(Mix("Franks", (Swap(FORAGERS, SHEPHERDS),)),))
    raised = replace(borrowed, raised={SHEPHERDS: "improved"})

    assert version(made_up, raised, "Franks", FORAGERS) == "normal"
    assert version(made_up, raised, "Britons", SHEPHERDS) == "normal"


@pytest.mark.parametrize("civ", ["Britons", "Franks"])
def test_a_raised_version_is_taken_and_given_back(made_up: Stock, civ: str) -> None:
    base = SHEPHERDS if civ == "Britons" else FORAGERS
    save = Save(mixing=replace(RAISED, civ=civ))
    if civ == "Franks":
        save = change.swap(save, made_up, MINE, FORAGERS, SHEPHERDS)

    better = change.set_version(save, made_up, MINE, base, "improved")

    assert version(made_up, better.mixing, civ, base) == "improved"
    assert version(made_up, change.set_version(better, made_up, MINE, base, "normal").mixing, civ, base) == "normal"


def test_the_choice_is_kept_in_the_save(made_up: Stock, tmp_path: Path) -> None:
    save = change.set_version(Save(mixing=RAISED), made_up, MINE, SHEPHERDS, "improved")
    save_file.write(save, tmp_path / "save.json")

    assert save_file.read(tmp_path / "save.json").save == save


def test_a_version_that_is_not_yours_or_has_no_room_is_refused(made_up: Stock) -> None:
    with pytest.raises(ValueError, match="have"):
        _ = change.set_version(Save(mixing=RAISED), made_up, MINE, SHEPHERDS, "perfect")
    tight = barely(made_up)
    save = Save(mixing=replace(BORROWED, raised={FORAGERS: "improved"}))
    with pytest.raises(ValueError, match=str(tight.prices.extras[FORAGERS]["improved"])):
        _ = change.set_version(save, tight, MINE, SHEPHERDS, "improved")


def test_improving_is_bought_also_where_it_has_no_room(made_up: Stock) -> None:
    tight = barely(made_up)
    rich = Save(purse={"shards:Franks": 1000}, mixing=replace(BORROWED, beaten={FORAGERS: "improved"}))

    after = change.improve(rich, tight, MINE, FACTS, SHEPHERDS)

    assert after.mixing.raised == {FORAGERS: "improved"}
    assert version(tight, after.mixing, "Britons", SHEPHERDS) == "normal"


def test_an_improved_piece_stands_at_once_in_its_own_civilization(made_up: Stock) -> None:
    prices = made_up.prices
    full = replace(made_up, prices=replace(prices, rooms={**prices.rooms, "Britons": 0}))
    rich = Save(purse={"shards:Britons": 1000}, mixing=Mixing(beaten={SHEPHERDS: "improved"}))

    after = change.improve(rich, full, MINE, FACTS, SHEPHERDS)

    assert version(full, after.mixing, "Britons", SHEPHERDS) == "improved"


def test_a_card_of_a_run_puts_its_version_into_the_civilization(made_up: Stock) -> None:
    after = taken(Mixing(), Card(piece=SHEPHERDS, version="improved", base=SHEPHERDS))

    assert version(made_up, after, "Britons", SHEPHERDS) == "improved"


TWO = Mixing(mixes=(Mix("Britons", (Swap(SHEPHERDS, FORAGERS), Swap("britons/archer_range", "franks/mounted_hp"))),))


def test_more_swaps_than_the_upgrades_open_stay_and_are_said(made_up: Stock) -> None:
    said = limits.overrun(made_up, MINE, TWO)

    assert "Civ Bonuses level 2" in said
    assert [each.changed for each in standing(made_up, TWO, TWO.of("Britons"))].count(True) == 2
    prices = made_up.prices
    shown = replace(
        made_up,
        prices=replace(prices, rooms={**prices.rooms, "Britons": 200}),
        offered=made_up.offered | {("franks/throwing_axeman", "normal")},
        removable=made_up.removable | {"britons/longbowman"},
    )
    assert not change.lock(shown, MINE, TWO, "britons/longbowman", "franks/throwing_axeman")


def test_the_screen_offers_the_versions_that_you_have(made_up: Stock, tmp_path: Path) -> None:
    civs = opened(tmp_path, made_up, Save(mixing=RAISED))
    place = next(each for each in civs.your_civs().places if each.key == SHEPHERDS)
    assert (place.level, [each.level for each in place.owned]) == ("normal", ["normal", "improved"])

    shown = civs.set_version(SHEPHERDS, "normal")
    assert shown.places
    # Shut at first: the unique unit is all that is open.
    assert all(each.level == "normal" for each in shown.places)
