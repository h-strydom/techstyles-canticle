"""Walks the tree of Return of Rome with a player of our own."""

from dataclasses import replace

import pytest

from ror_missions.conversion import switched
from ror_missions.limits import check_limits, reachable
from ror_missions.written import Taker

VILLAGER, TOWN_CENTER, BARRACKS, RANGE, RANGE_IN_BRONZE, BOWMAN = 83, 109, 12, 87, 10, 4
START = (VILLAGER, TOWN_CENTER)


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
    assert "can still build ARCHERY_RANGE, ARCHERY_RANGE_AGE3, ARCHERY_RANGE_AGE4" in _wrong("Archery Range", _player())
    assert "BOWMAN" in _wrong("Archery Range", _player())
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
    assert "ARCHERY_RANGE_AGE3" in _wrong("Archery Range", only_first)


def test_a_list_of_units_leaves_a_way_in() -> None:
    player = replace(_player(), without_units=(BOWMAN,))
    wrong = _wrong("Archery Range", player)
    assert "COMPOSITE_BOWMAN" in wrong
    assert ", BOWMAN" not in wrong


def test_a_building_that_stands_is_a_note_and_not_a_mistake() -> None:
    for form in (RANGE, RANGE_IN_BRONZE):
        found = check_limits(("Archery Range",), _player("Archery Range"), (*START, form))
        assert found.wrong == []
        (note,) = found.notes
        assert "one stands" in note
        assert "BOWMAN" in note


def test_a_player_without_a_builder_reaches_nothing() -> None:
    assert _wrong("Archery Range", _player(), (BARRACKS,)) == ""


def test_an_age_that_has_begun_opens_what_it_brings() -> None:
    assert "SIEGE_WORKSHOP" in _wrong("Siege Workshop", _player("Iron Age", age=2))
    assert "SIEGE_WORKSHOP" not in _wrong("Siege Workshop", _player("Bronze Age"))


def test_gates_come_with_walls_and_trade_carts_with_the_market() -> None:
    """What Return of Rome has on top follows its trunk (comfort.md)."""
    gates, cart = (487, 792), 128
    free = reachable(_player(), START)
    assert {*gates, cart} <= free
    assert not {*gates, cart} & reachable(_player("Granary", "Market"), START)


def test_an_age_that_a_player_starts_in_cannot_be_forbidden_any_more() -> None:
    """One original mission forbids an opponent the Tool Age and starts him in a later one."""
    assert _wrong("Tool Age", _player("Tool Age", "Iron Age", age=2)) == ""
    assert _wrong("Iron Age", _player("Tool Age", age=2)) != ""
