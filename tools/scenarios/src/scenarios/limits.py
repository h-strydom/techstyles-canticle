"""Checks what a scenario switches off in its options, with the technology tree of its game."""

from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path

from scenarios.library import Scenario, opened
from techtree.limits import Problem, check
from techtree.rules import Game
from techtree.switches import by_numbers
from techtree.tree import Tree, UnknownNameError
from techtree.walk import Off, Player, Start

PLAYERS = 8
FIRST_AGE = 2  # What stands in the file for a start in the first age. The next ages follow.
RANDOM = "RANDOM"
NAMED = 5  # So many civilizations are named when a problem is only with some.


def _peoples(tree: Tree, inside: str) -> list[str]:
    """Find a civilization by the name that the file has. A random one can be each of them."""
    if RANDOM in inside:
        return list(tree.peoples)
    for name, people in tree.peoples.items():
        if people.inside == inside:
            return [name]
    raise UnknownNameError(f"{tree.game} has no civilization {inside}. Is this the tree of the right game?")


def _joined(found: dict[str, list[Problem]]) -> Iterator[Problem]:
    """Join the problems of all civilizations that a player can get. What is not the same for all names some."""
    by: dict[Problem, list[str]] = {}
    for people, problems in found.items():
        for problem in problems:
            by.setdefault(problem, []).append(people)
    for problem, peoples in by.items():
        if len(peoples) == len(found):
            yield problem
        elif problem.refused or problem.kind == "unknown":
            some = ", ".join(peoples[:NAMED]) + (f" and {len(peoples) - NAMED} more" if len(peoples) > NAMED else "")
            yield replace(problem, text=f"If the random civilization is one of {some}: {problem.text}")


def of_scenario(scenario: Scenario, tree: Tree) -> Iterator[tuple[int, Problem]]:
    """Give the problems of each player who has something switched off, with his number.

    It looks at the options only, and not at triggers. Who has nothing on the map starts with a town center and a
    villager, as far as this check goes.

    Raises:
        UnknownNameError: a civilization is not in the tree.
    """
    for number in range(1, PLAYERS + 1):
        player = scenario.player_manager.players[number]
        things = frozenset([*(player.disabled_units or ()), *(player.disabled_buildings or ())])
        off = Off(things, frozenset(player.disabled_techs or ()))
        if not player.active or off == Off():
            continue
        kinds = {unit.unit_const for unit in scenario.unit_manager.units[number]}
        standing = tuple(sorted(kinds & set(tree.things))) or None
        age = max(int(player.starting_age) - FIRST_AGE, 0)
        last = len(tree.ages) - 1
        start = Start(min(age, last), standing, finished=age > last)
        peoples = _peoples(tree, str(getattr(player.civilization, "value", player.civilization)))
        limits = by_numbers(tree, off)
        for problem in _joined({each: check(Player(tree, Game(each), start), limits) for each in peoples}):
            yield number, problem


def of_file(path: Path, tree: Tree) -> Iterator[tuple[int, Problem]]:
    """Give the problems of a scenario file, as `of_scenario` does.

    Raises:
        UnreadableError: the library cannot read the file.
        UnknownNameError: a civilization is not in the tree.
    """
    scenario = opened(path)  # The library forgets a scenario that nobody holds.
    yield from of_scenario(scenario, tree)
