"""No sum of everything that gives a thing goes past its end, and no factor past what all may come to."""

from dataclasses import replace
from math import prod
from pathlib import Path

import pytest

from crucible.battle import POPULATION
from crucible.civs import load as loading
from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.civs.official import ATTRIBUTES
from crucible.give import caps
from crucible.give.commands import commands
from crucible.give.model import Change, Command, Gift, Lasting

LIMITS = caps.load()


def of(*effects: Effect) -> list[Command]:
    return [command for each in effects for command in commands(load(), each)]


def capped(found: list[Command], *, player: bool = True) -> list[Command]:
    return caps.capped(found, player=player, population=POPULATION)


def total(found: list[Command]) -> float:
    return sum(each.count if isinstance(each, Gift) else each.value for each in found if not isinstance(each, Lasting))


def together(found: list[Command]) -> float:
    """What all factors on one number of one thing come to."""
    unit = next(each.target for each in found if isinstance(each, Change))
    return round(prod(each.value for each in found if isinstance(each, Change) and each.target == unit), 6)


def test_population_from_many_sources_ends_at_the_cap() -> None:
    people = Effect("give", stat="population_cap", value=LIMITS.population)
    assert total(capped(of(people, people))) == LIMITS.population - POPULATION


def test_a_kind_that_has_a_number_ends_there_too(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(caps, "load", lambda: replace(LIMITS, resources={"food": 100}, villagers=5))
    food = Effect("give", stat="food", value=60)
    settlers = Effect("start_units", on=("Villager (Male)",), value=3)
    assert total(capped(of(food, food, food))) == 100
    assert total(capped(of(settlers, settlers))) == 5


def test_a_discount_stops_lower_for_a_player_than_for_a_computer() -> None:
    half = Effect("times", stat="food_cost", on=("@villagers",), value=0.5)
    for player, most in ((True, LIMITS.discount_player), (False, LIMITS.discount_computer)):
        assert together(capped(of(half, half, half, half), player=player)) == round(1 - most / 100, 6)


def test_a_building_never_takes_less_than_what_is_left_of_its_time() -> None:
    fast = Effect("faster", stat="train_time", on=("House",), value=3.0)
    assert together(capped(of(fast, fast))) == round(1 - LIMITS.build_time_saved / 100, 6)
    soldiers = Effect("faster", stat="train_time", on=("@all_military",), value=3.0)
    assert together(capped(of(soldiers, soldiers))) < 1 - LIMITS.build_time_saved / 100  # training may be instant


def test_traders_from_many_sources_end_at_the_cap() -> None:
    fast = Effect("times", stat="speed", on=("@trade_units",), value=1.4)
    assert together(capped(of(fast, fast))) == round(1 + LIMITS.faster_trade / 100, 6)


def test_what_is_under_every_cap_is_left_as_it_was() -> None:
    plain = of(
        Effect("give", stat="wood", value=5000),
        Effect("times", stat="food_cost", on=("@villagers",), value=0.9),
        Effect("faster", stat="train_time", on=("House",), value=1.5),
    )
    assert capped(plain) == plain


def test_a_builder_who_works_faster_counts_toward_the_time_of_a_building() -> None:
    fast = Effect("faster", stat="train_time", on=("House",), value=3.0)
    builder = Effect("times", stat="work_rate", on=("Builder",), value=1.6)
    found = capped(of(fast, fast, builder))
    speed = together([each for each in found if isinstance(each, Change) and each.what != str(ATTRIBUTES["work_rate"])])
    assert round(speed * 1 / 1.6, 3) >= round(1 - LIMITS.build_time_saved / 100, 3)


def test_a_trader_who_works_faster_counts_toward_faster_trade() -> None:
    fast = Effect("times", stat="speed", on=("Trade Cog",), value=1.4)
    richer = Effect("times", stat="work_rate", on=("Trade Cog",), value=1.25)
    found = [each for each in capped(of(fast, fast, richer)) if isinstance(each, Change)]
    assert round(prod(each.value for each in found), 3) == round(1 + LIMITS.faster_trade / 100, 3)


def test_the_civilizations_are_not_read_again_for_every_command(monkeypatch: pytest.MonkeyPatch) -> None:
    found = of(Effect("faster", stat="train_time", on=("House",), value=3.0))
    _ = capped(found)
    read: list[Path] = []
    real = loading._read  # pyright: ignore[reportPrivateUsage] what every reading of them goes through

    def noted(path: Path) -> object:
        read.append(path)
        return real(path)

    monkeypatch.setattr(loading, "_read", noted)
    _ = capped(found)
    assert not read
