"""The Glory Store: levels and their prices, what is for sale, and that a battle gives the player, and him alone,
what he bought."""

from collections import Counter
from collections.abc import Mapping
from dataclasses import replace
from itertools import pairwise
from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from melee_battles import POOL, battle
from test_saves import desk_of, saved

from crucible.battle import POPULATION
from crucible.civs.load import load
from crucible.field import NOBODY, YOU, Kind
from crucible.give import caps
from crucible.give.able import why_not
from crucible.give.commands import things_of
from crucible.give.model import Change
from crucible.melee import glory
from crucible.melee.battle_of import battle_of
from crucible.melee.entries import GLORY, entries
from crucible.melee.save import Save
from crucible.melee.unlock import RefusedError
from crucible.melee.yours import Yours
from crucible.saves import transfer
from crucible.saves.shelf import Shelf
from interface_art.keep import PICTURES

ALL = glory.upgrades().values()
GIVEN = [each for each in ALL if each.can_be_given]


def seen(found: Mapping[str, glory.Upgrade]) -> dict[str, glory.Upgrade]:
    """Give every upgrade as it is once all that can be given was seen in the game."""
    return {
        name: replace(each, seen="seen", mastery=replace(each.mastery, seen="seen") if each.mastery else None)
        for name, each in found.items()
    }


def _id(upgrade: glory.Upgrade) -> str:
    return upgrade.id


@pytest.fixture
def all_seen(monkeypatch: pytest.MonkeyPatch) -> None:
    found = seen(glory.upgrades())
    monkeypatch.setattr(glory, "upgrades", lambda: found)


@pytest.mark.parametrize("upgrade", ALL, ids=_id)
def test_every_upgrade_has_its_picture_and_is_given_or_says_why_not(upgrade: glory.Upgrade) -> None:
    assert f"store/{upgrade.art}" in PICTURES
    assert (upgrade.top is None) == (upgrade.mastery is None)
    assert upgrade.can_be_given != bool(upgrade.why_not)
    if upgrade.mastery:
        assert upgrade.mastery.can_be_given != bool(upgrade.mastery.why_not)


@pytest.mark.parametrize("upgrade", GIVEN, ids=_id)
def test_what_is_said_to_be_given_reaches_a_battle(upgrade: glory.Upgrade) -> None:
    mastery = upgrade.mastery
    given = [*upgrade.effects(1), *(mastery.effects if mastery else ())]
    assert not given or why_not(load(), given) == ""
    mine = glory.with_upgrades(Yours(), Save(upgrades={upgrade.id: 1}))
    assert mine.commands or mine.builds


@pytest.mark.parametrize("upgrade", ALL, ids=_id)
def test_the_first_step_is_the_largest_and_every_level_gives_and_costs(upgrade: glory.Upgrade) -> None:
    levels = range(upgrade.top or 10)
    steps = [upgrade.total(n + 1) - upgrade.total(n) for n in levels]
    assert all(steps[0] >= step > 0 for step in steps)
    assert all(later <= earlier for earlier, later in pairwise(steps))
    assert all(upgrade.price(n) > 0 for n in levels)


def test_only_what_was_seen_in_the_game_is_sold_and_made_up_data_sells_all_that_can_be_given(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rich_one = rich()
    unseen = {name: replace(each, seen="") for name, each in glory.upgrades().items()}
    monkeypatch.setattr(glory, "upgrades", lambda: unseen)
    assert glory.offered(rich_one) == ()
    assert GLORY not in entries(rich_one)
    assert {each.id for each in glory.offered(rich_one, sample=True)} == {each.id for each in GIVEN}
    with pytest.raises(RefusedError):
        _ = glory.buy(rich_one, "granary")
    assert glory.buy(rich_one, "granary", sample=True).upgrades == {"granary": 1}
    assert [each.id for each in glory.offered(replace(rich_one, upgrades={"granary": 1}))] == ["granary"]


def rich(points: int = 100_000) -> Save:
    return Save(purse={"glory": points})


@pytest.mark.usefixtures("all_seen")
def test_a_level_is_paid_and_at_the_highest_the_mastery() -> None:
    granary = glory.upgrades()["granary"]
    save = glory.buy(rich(), "granary")
    assert save.purse["glory"] == 100_000 - granary.price(0)
    for _ in range(len(granary.values)):  # the last of these is the mastery
        save = glory.buy(save, "granary")
    assert (glory.level(save, granary), save.mastered) == (granary.top, ("granary",))
    with pytest.raises(RefusedError):
        _ = glory.buy(save, "granary")


@pytest.mark.usefixtures("all_seen")
def test_an_endless_upgrade_goes_on_and_each_level_costs_more() -> None:
    drill = glory.upgrades()["barracks_drill"]
    save = rich()
    for _ in range(12):
        save = glory.buy(save, drill.id)
    assert drill.total(12) > drill.total(11)
    assert drill.price(11) > drill.price(10)
    assert glory.level(save, drill) == 12


@pytest.mark.usefixtures("all_seen")
@pytest.mark.parametrize(("save", "name"), [(rich(10), "granary"), (rich(), "no_such"), (rich(), "tithes")])
def test_nothing_is_paid_for_what_cannot_be_had(save: Save, name: str) -> None:
    with pytest.raises(RefusedError):
        _ = glory.buy(save, name)


def test_a_value_shown_is_the_one_that_the_player_gets() -> None:
    people = glory.upgrades()["growing_realm"]
    assert str(POPULATION + people.total(2)) in people.said(2)
    assert str(POPULATION + people.total(2)) in people.every()


def test_a_battle_gives_what_was_bought_to_the_player_alone() -> None:
    rolled = battle(2)
    save = replace(rich(), upgrades={"granary": 2, "barracks_drill": 1}, mastered=("granary",))
    plain, bought = battle_of(rolled, POOL, 1), battle_of(rolled, POOL, 1, glory.with_upgrades(Yours(), save))
    assert len(bought.players[0].commands) > len(plain.players[0].commands)
    assert bought.players[1:] == plain.players[1:]


def test_bought_buildings_and_the_boar_stand_on_the_map_beside_the_others() -> None:
    save = replace(rich(), upgrades={"foundations": 6, "flock": 5}, mastered=("foundations", "flock"))
    plain = battle_of(battle(2), POOL, 1).field()
    bought = battle_of(battle(2), POOL, 1, glory.with_upgrades(Yours(), save)).field()
    added = bought.things[len(plain.things) :]
    assert bought.things[: len(plain.things)] == plain.things
    assert {(thing.kind, thing.player) for thing in added} >= {(Kind.BLACKSMITH, YOU), (Kind.BOAR, NOBODY)}
    assert sum(thing.player == YOU for thing in added) == len(glory.upgrades()["foundations"].builds) + 1
    before = {tile for thing in plain.things for tile in thing.tiles()}
    new = [tile for thing in added for tile in thing.tiles()]
    assert len(new) == len(set(new))
    assert not before & set(new)


@pytest.mark.usefixtures("all_seen")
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


def test_no_upgrade_gives_a_discount_but_for_free_outposts() -> None:
    every = [each for upgrade in GIVEN for each in upgrade.effects(5)]
    every += [each for upgrade in GIVEN if upgrade.mastery for each in upgrade.mastery.effects]
    assert {each.on for each in every if each.stat.endswith("_cost") or each.do == "techs_cost"} == {("Outpost",)}
    mine = glory.with_upgrades(Yours(), replace(rich(), mastered=("quarry",)))
    outpost = caps.capped(mine.commands, player=True, population=POPULATION)
    assert [each.value for each in outpost if isinstance(each, Change)] == [0, 0]  # not cut to the cap


def test_an_endless_upgrade_stops_at_the_cap_of_its_kind(monkeypatch: pytest.MonkeyPatch) -> None:
    limits = replace(caps.load(), resources={"food": 400})
    monkeypatch.setattr(caps, "load", lambda: limits)
    endless = replace(glory.upgrades()["granary"], then=500, mastery=None, seen="seen")
    level = len(endless.values) + 3
    assert endless.total(level) == 400
    assert glory.cost(replace(rich(), upgrades={endless.id: level}), endless) is None


def reached(name: str) -> set[str]:
    """Give the names of all that an upgrade reaches."""
    gives = glory.upgrades()[name].gives[0]
    return set(things_of(load(), gives.on)) - set(things_of(load(), gives.but))


def test_castle_levy_is_for_everything_that_a_castle_trains() -> None:
    wanted = {"Longbowman", "Elite Chu Ko Nu", "Mangudai", "Janissary", "Organ Gun", "Huskarl", "Trebuchet", "Petard"}
    assert wanted <= reached("castle_levy")


def test_no_unit_gets_two_of_the_training_upgrades() -> None:
    found = Counter(
        name for upgrade in ALL if upgrade.gives and upgrade.gives[0].do == "faster" for name in reached(upgrade.id)
    )
    assert [name for name, times in found.items() if times > 1] == []


def test_town_builders_reach_every_building_that_the_others_do_not() -> None:
    catalogue = load()
    buildings = {each.ID for each in BuildingInfo}
    others = set[str]()
    for name in ("masons", "camp_builders"):
        others |= reached(name)
    rest = {name for name, numbers in catalogue.things.items() if name and buildings & set(numbers)} - others
    assert rest == reached("town_builders")
    assert {"Fish Trap", "Caravanserai", "Feitoria", "Pasture"} <= rest
