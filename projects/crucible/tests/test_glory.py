"""The Glory Store: levels and their prices, and that a battle gives the player, and him alone, what he bought."""

from dataclasses import replace
from itertools import pairwise
from pathlib import Path

import pytest
from melee_battles import POOL, battle
from test_saves import desk_of, saved

from crucible.battle import POPULATION
from crucible.civs.load import load
from crucible.give import caps
from crucible.give.able import why_not
from crucible.melee import glory
from crucible.melee.battle_of import battle_of
from crucible.melee.save import Save
from crucible.melee.unlock import RefusedError
from crucible.melee.yours import Yours
from crucible.saves import transfer
from crucible.saves.shelf import Shelf
from interface_art.keep import PICTURES

ALL = glory.upgrades().values()


@pytest.mark.parametrize("upgrade", ALL, ids=lambda each: each.id)
def test_every_upgrade_is_one_that_a_battle_can_give(upgrade: glory.Upgrade) -> None:
    given = [upgrade.effect(1), *(upgrade.mastery.effects if upgrade.mastery else ())]
    assert why_not(load(), given) == ""
    assert f"store/{upgrade.art}" in PICTURES
    assert (upgrade.top is None) == (upgrade.mastery is None)


@pytest.mark.parametrize("upgrade", ALL, ids=lambda each: each.id)
def test_the_first_step_is_the_largest_and_every_level_gives_and_costs(upgrade: glory.Upgrade) -> None:
    levels = range(upgrade.top or 10)
    steps = [upgrade.total(n + 1) - upgrade.total(n) for n in levels]
    assert all(steps[0] >= step > 0 for step in steps)
    assert all(later <= earlier for earlier, later in pairwise(steps))
    assert all(upgrade.price(n) > 0 for n in levels)


def rich(points: int = 100_000) -> Save:
    return Save(purse={"glory": points})


def test_a_level_is_paid_and_at_the_highest_the_mastery() -> None:
    granary = glory.upgrades()["granary"]
    save = glory.buy(rich(), "granary")
    assert save.purse["glory"] == 100_000 - granary.price(0)
    for _ in range(len(granary.values)):  # the last of these is the mastery
        save = glory.buy(save, "granary")
    assert (glory.level(save, granary), save.mastered) == (granary.top, ("granary",))
    with pytest.raises(RefusedError):
        _ = glory.buy(save, "granary")


def test_an_endless_upgrade_goes_on_past_its_listed_steps() -> None:
    drill = glory.upgrades()["drill"]
    save = rich()
    for _ in range(12):
        save = glory.buy(save, "drill")
    assert drill.total(12) > drill.total(11)
    assert drill.price(11) > drill.price(10)
    assert glory.level(save, drill) == 12


@pytest.mark.parametrize(("save", "name"), [(rich(10), "granary"), (rich(), "no_such")])
def test_nothing_is_paid_for_what_cannot_be_had(save: Save, name: str) -> None:
    with pytest.raises(RefusedError):
        _ = glory.buy(save, name)


def test_a_value_shown_is_the_one_that_the_player_gets() -> None:
    housing = glory.upgrades()["housing"]
    assert str(POPULATION + housing.total(2)) in housing.said(2)


def test_a_battle_gives_what_was_bought_to_the_player_alone() -> None:
    rolled = battle(2)
    save = replace(rich(), upgrades={"granary": 2, "drill": 1}, mastered=("granary",))
    plain, bought = battle_of(rolled, POOL, 1), battle_of(rolled, POOL, 1, glory.with_upgrades(Yours(), save))
    assert len(bought.players[0].commands) > len(plain.players[0].commands)
    assert bought.players[1:] == plain.players[1:]


def test_the_store_buys_in_the_open_save_and_an_export_takes_it_along(tmp_path: Path) -> None:
    name = Shelf(tmp_path).add(Save(purse={"glory": glory.upgrades()["settlers"].price(0)}))
    desk = desk_of(tmp_path)
    _ = desk.open(name)
    table = desk.table()
    bought = table.buy("settlers")
    assert not bought.said
    assert bought.glory == 0
    refused = table.buy("settlers")
    assert refused.said
    assert saved(tmp_path, name).upgrades == {"settlers": 1}
    assert transfer.read(desk.export(name).text).upgrades == {"settlers": 1}


def test_no_upgrade_and_no_mastery_gives_a_discount() -> None:
    for upgrade in ALL:
        for each in (upgrade.effect(5), *(upgrade.mastery.effects if upgrade.mastery else ())):
            assert not each.stat.endswith("_cost")
            assert each.do != "techs_cost"


def test_an_endless_upgrade_stops_at_the_cap_of_its_kind(monkeypatch: pytest.MonkeyPatch) -> None:
    limits = replace(caps.load(), resources={"food": 400})
    monkeypatch.setattr(caps, "load", lambda: limits)
    endless = replace(glory.upgrades()["granary"], then=500, mastery=None)
    level = len(endless.values) + 3
    assert endless.total(level) == 400
    assert glory.cost(replace(rich(), upgrades={endless.id: level}), endless) is None
