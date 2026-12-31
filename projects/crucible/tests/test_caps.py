"""No sum of everything that gives a thing goes past its end, and no discount past what a player may have."""

from math import prod

from crucible.battle import POPULATION
from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.give import caps
from crucible.give.commands import commands
from crucible.give.model import Change, Command, Gift

LIMITS = caps.load()


def of(*effects: Effect) -> list[Command]:
    return [command for each in effects for command in commands(load(), each)]


def total(found: list[Command]) -> float:
    return sum(each.count if isinstance(each, Gift) else each.value for each in found)


def test_what_many_sources_give_ends_at_the_cap() -> None:
    food = Effect("give", stat="food", value=LIMITS.resources["food"] - 1)
    assert total(caps.capped(of(food, food, food), player=True, population=POPULATION)) == LIMITS.resources["food"]
    people = Effect("give", stat="population_cap", value=250)
    given = total(caps.capped(of(people, people), player=True, population=POPULATION))
    assert given == LIMITS.population - POPULATION
    settlers = Effect("start_units", on=("Villager (Male)",), value=LIMITS.villagers)
    assert total(caps.capped(of(settlers, settlers), player=True, population=POPULATION)) == LIMITS.villagers


def test_a_discount_stops_lower_for_a_player_than_for_a_computer() -> None:
    half = Effect("times", stat="food_cost", on=("@villagers",), value=0.5)
    for player, most in ((True, LIMITS.discount_player), (False, LIMITS.discount_computer)):
        found = caps.capped(of(half, half, half, half), player=player, population=POPULATION)
        unit = next(each.target for each in found if isinstance(each, Change))
        left = prod(each.value for each in found if isinstance(each, Change) and each.target == unit)
        assert round(left, 6) == round(1 - most / 100, 6)


def test_what_is_under_every_cap_is_left_as_it_was() -> None:
    plain = of(
        Effect("give", stat="wood", value=5),
        Effect("times", stat="food_cost", on=("@villagers",), value=0.9),
        Effect("faster", stat="train_time", on=("@villagers",), value=3.0),
    )
    assert caps.capped(plain, player=True, population=POPULATION) == plain
