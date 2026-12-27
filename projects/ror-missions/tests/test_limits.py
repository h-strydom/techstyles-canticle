"""Walks the tree of Return of Rome with a player of our own."""

from dataclasses import replace
from pathlib import Path

import pytest

from ror_missions.comfort import switched_on
from ror_missions.conversion import switched
from ror_missions.kept import KEPT, all_missions
from ror_missions.layout import convert, short_name
from ror_missions.limits import check_limits, reachable, researched
from ror_missions.written import Taker, read_written

VILLAGER, TOWN_CENTER, BARRACKS, RANGE, RANGE_IN_BRONZE, BOWMAN = 83, 109, 12, 87, 10, 4
START = (VILLAGER, TOWN_CENTER)
HOUSE, GRANARY, STORAGE_PIT, DOCK, FISHING_BOAT = 70, 68, 562, 45, 13


def _player(*forbidden: str, age: int = 0) -> Taker:
    return Taker(
        name="",
        human=True,
        civilization="GREEK-CIV",
        buildings_of="GREEK-CIV",
        age=age,
        stock=(0, 0, 0, 0),
        population=50,
        stances=(),
        without_units=(),
        without_buildings=switched(forbidden, "buildings"),
        without_technologies=switched(forbidden, "technologies"),
    )


def _wrong(claimed: str, player: Taker, standing: tuple[int, ...] = START) -> str:
    return "\n".join(check_limits((claimed,), player, standing).wrong)


def test_without_a_limit_everything_is_in_reach() -> None:
    assert "can still build Archery Range Age2, Archery Range Age3, Archery Range Age4" in _wrong(
        "Archery Range", _player()
    )
    assert "Bowman" in _wrong("Archery Range", _player())
    for age in ("Tool Age", "Bronze Age", "Iron Age"):
        assert _wrong(age, _player()) == f"{age} is forbidden, and he can still reach it."


@pytest.mark.parametrize(
    "name",
    [
        *("Granary", "Storage Pit", "Dock", "Barracks", "Market", "Archery Range", "Stable", "Temple"),
        *("Government Center", "Siege Workshop", "Academy", "Tool Age", "Bronze Age", "Iron Age", "Town Center"),
        "Wonder",
    ],
)
def test_the_trunk_closes_every_way(name: str) -> None:
    assert _wrong(name, _player()) != ""
    assert _wrong(name, _player(name)) == ""


def test_the_first_form_of_a_building_alone_leaves_a_way_in() -> None:
    """The later ages have an Archery Range with another id, which the older version did not always see."""
    player = _player()
    only_first = replace(player, without_buildings=(RANGE,))
    assert "Archery Range Age3" in _wrong("Archery Range", only_first)


@pytest.mark.parametrize("age", [0, 1, 2, 3])
@pytest.mark.parametrize(
    ("name", "forms"),
    [("Archery Range", (87, 10, 14)), ("Barracks", (12, 498, 132, 20)), ("Town Center", (621, 617, 484, 597))],
)
def test_each_form_that_is_left_is_a_way_in(name: str, forms: tuple[int, ...], age: int) -> None:
    """Whatever comes first, the building or the age."""
    if name == "Barracks" and age < 2:
        pytest.skip(
            "Without the first Barracks there is no way to the Bronze Age, so its later forms are out of reach."
        )
    for form in forms:
        player = replace(_player(age=age), without_buildings=tuple(each for each in forms if each != form))
        assert "can still build" in _wrong(name, player)


def test_a_player_without_limits_gets_ships() -> None:
    """The Dock starts technology 0, which is easily taken for nothing."""
    trade_boat, war_galley, dock = 17, 21, 45
    assert {trade_boat, war_galley} <= reachable(_player(), START)
    (note,) = check_limits(("Dock",), _player("Dock"), (*START, dock)).notes
    assert "Fishing Boat" in note


def test_a_town_center_that_stands_is_a_note() -> None:
    (note,) = check_limits(("Town Center",), _player("Town Center"), START).notes
    assert "VMBAS" in note


def test_a_list_of_units_leaves_a_way_in() -> None:
    player = replace(_player(), without_units=(BOWMAN,))
    wrong = _wrong("Archery Range", player)
    assert "Composite Bowman" in wrong
    assert "make Bowman" not in wrong


def test_a_building_that_stands_is_a_note_and_not_a_mistake() -> None:
    for form in (RANGE, RANGE_IN_BRONZE):
        found = check_limits(("Archery Range",), _player("Archery Range"), (*START, form))
        assert found.wrong == []
        (note,) = found.notes
        assert "one stands" in note
        assert "Bowman" in note


def test_a_player_without_a_builder_reaches_nothing() -> None:
    assert _wrong("Archery Range", _player(), (BARRACKS,)) == ""


def test_a_town_center_that_he_builds_makes_villagers_and_ages() -> None:
    assert VILLAGER in reachable(_player(age=2), (VILLAGER,))
    assert "Iron Age" in _wrong("Iron Age", _player(age=2), (VILLAGER,))


def test_an_age_that_has_begun_opens_what_it_brings() -> None:
    assert "Siege Workshop Age3" in _wrong("Siege Workshop", _player("Iron Age", age=2))
    assert "Siege Workshop Age3" not in _wrong("Siege Workshop", _player("Bronze Age"))


def test_gates_come_with_walls_and_trade_carts_with_the_market() -> None:
    """What Return of Rome has on top follows its trunk (comfort.md)."""
    gates, cart = (487, 792), 128
    free = reachable(_player(), START)
    assert {*gates, cart} <= free
    assert not {*gates, cart} & reachable(_player("Granary", "Market"), START)


def test_an_age_that_a_player_starts_in_cannot_be_forbidden_any_more() -> None:
    """One original mission forbids an opponent the Tool Age and starts him in a later one."""
    found = check_limits(("Tool Age",), _player("Tool Age", "Iron Age", age=2), START)
    assert (found.wrong, found.notes) == ([], ["Tool Age is forbidden, and he starts in it or after it."])
    assert _wrong("Iron Age", _player("Tool Age", age=2)) != ""


@pytest.mark.parametrize(
    ("mission", "made"),
    [
        ("ascent-of-egypt-1", {HOUSE, VILLAGER}),
        ("ascent-of-egypt-2", {DOCK, GRANARY, STORAGE_PIT, HOUSE, VILLAGER, FISHING_BOAT}),
    ],
)
def test_the_first_missions_of_egypt_offer_only_what_the_owner_named(
    mission: str, made: set[int], tmp_path: Path
) -> None:
    """Hunting has houses and villagers. Foraging adds places to bring food and wood, and the Fishing Boat."""
    (found,) = (each for each in all_missions(KEPT) if short_name(each) == mission)
    written = read_written(convert(found, tmp_path, switched_on()))
    you, standing = written.players[0], [thing.kind for thing in written.objects if thing.owner == 1]
    assert reachable(you, standing) == made
    assert researched(you, standing) == []


GRANARY_ROW, PIT_ROW = {"Stone Wall", "Watch Tower"}, {"Gold Mining", "Stone Mining"}


@pytest.mark.parametrize(
    ("name", "gone"),
    [
        ("ascent-of-egypt-4", GRANARY_ROW),
        ("ascent-of-egypt-6", GRANARY_ROW | PIT_ROW),
        ("ascent-of-egypt-7", set[str]()),
    ],
)
def test_walls_and_towers_open_with_trade(name: str, gone: set[str], tmp_path: Path) -> None:
    """The owner, 2026-12-27: "No walls/tower upgrades in farming missions". So it was in the older version too."""
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    you = read_written(convert(mission, tmp_path, switched_on())).players[0]
    have = set(researched(you, (*START, GRANARY, STORAGE_PIT)))
    assert (GRANARY_ROW | PIT_ROW) - have == gone
    walls_and_towers = {72, 79, 117, 155, 234, 235, 236} & reachable(you, (*START, GRANARY, STORAGE_PIT))
    assert bool(walls_and_towers) == (not gone)


def test_you_have_no_government_center_in_trade(tmp_path: Path) -> None:
    """The owner, 2026-12-27: "no government centre in the trading egypt mission". The others keep theirs."""
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == "ascent-of-egypt-7")
    written = read_written(convert(mission, tmp_path, switched_on()))
    forms = set(switched(("Government Center",), "buildings"))
    you, *others = (reachable(player, (*START, BARRACKS, GRANARY)) & forms for player in written.players)
    assert (you, all(others)) == (set(), True)
