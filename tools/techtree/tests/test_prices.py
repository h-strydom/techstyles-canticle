"""What bonuses do to costs and times."""

import invented_tree as c
import pytest

from techtree.prices import Prices
from techtree.tree import FOOD, GOLD, WOOD, Command, Cost, Tree


def _after(tree: Tree, *commands: Command) -> Prices:
    prices = Prices(tree)
    prices.apply(commands)
    return prices


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        (Command(5, c.SLINGER, -1, 100, 0.5), {FOOD: 20}),  # All costs of one thing.
        (Command(5, -1, 1, 103, 0.25), {FOOD: 10}),  # The food of a class.
        (Command(4, c.SLINGER, -1, 105, 5.0), {FOOD: 40, GOLD: 5}),
        (Command(0, c.SLINGER, -1, 104, 7.0), {FOOD: 40, WOOD: 7}),
        (Command(5, c.SLINGER, -1, 104, 2.0), {FOOD: 40}),  # Nothing stays nothing.
        (Command(15, c.SLINGER, -1, 100, 0.5), {FOOD: 20}),  # For the whole team.
        (Command(5, 9999, -1, 100, 0.5), {FOOD: 40}),  # A thing that we left out.
        (Command(25, c.SLINGER, -1, 100, 0.5), {FOOD: 40}),  # For enemies.
    ],
)
def test_the_cost_of_a_thing(tree: Tree, command: Command, expected: Cost) -> None:
    assert _after(tree, command).of_thing(c.SLINGER, tree.things[c.SLINGER], c.RANGE) == (expected, 8)


def test_the_time_of_a_thing(tree: Tree) -> None:
    prices = _after(tree, Command(5, c.SLINGER, -1, 101, 0.5))
    assert prices.of_thing(c.SLINGER, tree.things[c.SLINGER])[1] == 4


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        (Command(101, c.SLINGS, GOLD, 0, 0.0), ({FOOD: 100}, 30)),
        (Command(101, c.SLINGS, -1, 2, 0.5), ({FOOD: 50, GOLD: 25}, 30)),
        (Command(101, c.SLINGS, WOOD, 1, 9.0), ({FOOD: 100, GOLD: 50, WOOD: 9}, 30)),
        (Command(101, c.SLINGS, WOOD, 2, 9.0), ({FOOD: 100, GOLD: 50}, 30)),
        (Command(103, c.SLINGS, -1, 2, 0.5), ({FOOD: 100, GOLD: 50}, 15)),
        (Command(103, c.SLINGS, -1, -1, -10.0), ({FOOD: 100, GOLD: 50}, 20)),
        (Command(8, c.SLINGS, FOOD, -1, 0.0), ({GOLD: 50}, 30)),
        (Command(8, c.SLINGS, -1, -1, 3.0), ({FOOD: 100, GOLD: 50}, 3)),
    ],
)
def test_the_cost_of_a_technology(tree: Tree, command: Command, expected: tuple[Cost, int]) -> None:
    prices = _after(tree, command)
    assert prices.of_technology(c.SLINGS, tree.technologies[c.SLINGS], c.RANGE) == expected


def test_a_copy_changes_alone(tree: Tree) -> None:
    prices = Prices(tree)
    other = prices.copy()
    other.apply([Command(101, c.SLINGS, -1, 0, 0.0)])
    assert other.is_free(c.SLINGS)
    assert not prices.is_free(c.SLINGS)
