"""Your Civs holds a change against the room of the civilization."""

from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path

import pytest
from mixing_proofs import proven
from test_your_civs_screen import opened

from crucible.complexity.levels import Levels
from crucible.melee.save import Save
from crucible.mixing import change, gifts, limits
from crucible.mixing.have import Have
from crucible.mixing.model import Mix, Mixing, Swap
from crucible.mixing.stock import Stock

SHEPHERDS, ARCHERS, FORAGERS, MOUNTED = (
    "britons/shepherds",
    "britons/archer_range",
    "franks/foragers",
    "franks/mounted_hp",
)
CIVS = frozenset({"Britons", "Franks"})
TWO = Have(CIVS, Levels(civ_bonuses=2))


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def priced(stock: Stock, room: int, costs: Mapping[str, int]) -> Stock:
    prices = stock.prices
    return replace(
        stock, prices=replace(prices, costs={**prices.costs, **costs}, rooms={**prices.rooms, "Britons": room})
    )


def test_a_swap_over_the_room_is_refused_with_the_numbers(made_up: Stock) -> None:
    stock = priced(made_up, 50, {FORAGERS: 30, MOUNTED: 30})
    save = change.swap(Save(), stock, TWO, SHEPHERDS, FORAGERS)

    said = change.lock(stock, TWO, save.mixing, ARCHERS, MOUNTED)

    assert "30" in said
    assert "20" in said
    with pytest.raises(ValueError, match="20"):
        _ = change.swap(save, stock, TWO, ARCHERS, MOUNTED)


def test_a_kept_civilization_that_is_over_stays_and_says_so_and_can_go_back(made_up: Stock) -> None:
    cheap = priced(made_up, 50, {FORAGERS: 20, MOUNTED: 20})
    save = change.swap(Save(), cheap, TWO, SHEPHERDS, FORAGERS)
    save = change.swap(save, cheap, TWO, ARCHERS, MOUNTED)
    dear = priced(made_up, 50, {FORAGERS: 40, MOUNTED: 40})

    assert limits.overrun(cheap, TWO, save.mixing) == ""
    assert "80" in limits.overrun(dear, TWO, save.mixing)
    assert gifts.gifts(dear, save.mixing, save.mixing.of("Britons")) == gifts.gifts(
        cheap, save.mixing, save.mixing.of("Britons")
    )
    back = change.swap(save, dear, TWO, SHEPHERDS, SHEPHERDS)
    assert [each.piece for each in back.mixing.of("Britons").swaps] == [MOUNTED]


def test_exchanging_the_ages_moves_both_technologies(made_up: Stock) -> None:
    mine = Have(CIVS, Levels(unique_techs=4))
    # Nothing gives Warwolf yet, and the exchange is what is looked at here.
    made_up = replace(made_up, offered=made_up.offered | {("britons/warwolf", "normal")})

    moved = change.set_age(Save(), made_up, mine, "britons/yeomen", "imperial")

    assert {each.base: each.age for each in moved.mixing.of("Britons").moved} == {
        "britons/yeomen": "imperial",
        "britons/warwolf": "castle",
    }
    assert change.set_age(moved, made_up, mine, "britons/warwolf", "imperial").mixing.mixes == ()


def test_the_screen_says_when_a_kept_civilization_is_over(tmp_path: Path, made_up: Stock) -> None:
    stock = priced(made_up, 5, {FORAGERS: 33})
    mixing = Mixing(mixes=(Mix("Britons", (Swap(SHEPHERDS, FORAGERS),)),))

    assert "33" in opened(tmp_path, stock, Save(mixing=mixing)).your_civs().notice
