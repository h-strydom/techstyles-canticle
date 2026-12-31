"""The Store: a further civilization for Shards, and the Shards that a region takes."""

from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import PRICES, battle
from test_saves import desk_of, saved

from crucible.civs.origins import origins
from crucible.melee.model import Enemy
from crucible.melee.pay import lost, won
from crucible.melee.save import Save
from crucible.melee.unlock import RefusedError, unlock
from crucible.mixing.have import owned
from crucible.mixing.model import Mixing
from crucible.saves import transfer
from crucible.saves.shelf import Shelf

COST = 15
REGION = origins()["Franks"].region


def holding(own: int, region: int) -> Save:
    return Save(mixing=Mixing(civ="Goths"), purse={"shards:Franks": own, f"region:{REGION}": region})


def test_its_own_shards_are_paid_first_then_those_of_its_region() -> None:
    bought = unlock(holding(12, 7), "Franks", COST)
    assert owned(bought.mixing) == {"Goths", "Franks"}
    assert (bought.purse["shards:Franks"], bought.purse[f"region:{REGION}"]) == (0, 4)
    rich = unlock(holding(20, 7), "Franks", COST)
    assert (rich.purse["shards:Franks"], rich.purse[f"region:{REGION}"]) == (5, 7)


@pytest.mark.parametrize(
    ("save", "civ"),
    [
        (holding(10, 4), "Franks"),  # one short
        (holding(99, 99), "Goths"),  # the main one is the player's already
        (unlock(holding(30, 0), "Franks", COST), "Franks"),
        (holding(99, 99), "Nobodies"),
    ],
)
def test_nothing_is_paid_for_what_cannot_be_had(save: Save, civ: str) -> None:
    with pytest.raises(RefusedError):
        _ = unlock(save, civ, COST)


def test_the_britons_are_not_owned_by_a_save_with_another_main_civilization() -> None:
    assert owned(Mixing(civ="Maya")) == {"Maya"}


def test_some_shards_of_a_win_count_for_the_region_and_none_is_lost_by_it() -> None:
    plain = replace(PRICES, region_chance=0.0)
    found: Counter[str] = Counter()
    for number in range(1, 60):
        rolled = replace(battle(2), number=number, enemies=(Enemy("Franks"), Enemy("Maya")))
        dealt = sum(each.amount for each in won(rolled, plain) if each.kind == "shards")
        for each in won(rolled, PRICES):
            if each.kind == "region":
                assert each.civ in {origins()[enemy.civ].region for enemy in rolled.enemies}
            found[each.kind] += each.amount
        assert sum(each.amount for each in won(rolled, PRICES) if each.kind in {"shards", "region"}) == dealt
    assert found["region"]
    assert found["shards"] > found["region"]


def test_the_store_unlocks_in_the_open_save_and_an_export_takes_it_along(tmp_path: Path) -> None:
    name = Shelf(tmp_path).add(Save(mixing=Mixing(civ="Goths"), purse={"shards:Franks": PRICES.unlock_cost}))
    desk = desk_of(tmp_path)
    _ = desk.open(name)
    table = desk.table()
    offers = {each.card.name: each for each in table.shop().offers}
    assert offers["Franks"].ready
    assert offers["Goths"].owned
    assert not offers["Britons"].owned
    refused = table.unlock("Britons")
    assert refused.said
    assert refused.owned == 1
    bought = table.unlock("Franks")
    assert not bought.said
    assert bought.owned == 2
    assert "Franks" in owned(saved(tmp_path, name).mixing)
    assert "Franks" in owned(transfer.read(desk.export(name).text).mixing)


def test_a_draw_that_goes_to_the_region_stays_one_line_of_the_pay() -> None:
    every = replace(PRICES, region_chance=1.0)
    for rolled in (battle(1), battle(4)):
        fell = [True] * len(rolled.enemies)
        assert len(won(rolled, every)) == len(won(rolled, replace(PRICES, region_chance=0.0)))
        assert [each.by for each in lost(rolled, every, defeated=fell)] == list(range(len(rolled.enemies)))
