"""What the data does that no piece says, on a small invented tree."""

from collections.abc import Mapping

import pytest

from crucible.civs.load import Catalogue, effect
from crucible.civs.model import Borrowed, Effect, Group, Piece
from crucible.civs.official import compare
from crucible.civs.unsaid import UNSAID, spoken
from techtree.tree import BUILDING, Age, Command, People, Place, Technology, Thing, Tree

KNIGHT, ARCHER, FARMER, STABLE, LOOM, AXE = 38, 4, 590, 101, 22, 213


def tree(*commands: Command) -> Tree:
    made = (Place(STABLE, 10),)
    things = {
        KNIGHT: Thing("Knight", kind=12, places=made, cost={0: 60, 3: 75}, on=True),
        ARCHER: Thing("Archer", kind=0, places=made, cost={1: 25}, on=True),
        FARMER: Thing("Farmer", kind=4),
        STABLE: Thing("Stable", group=BUILDING, kind=3, places=(Place(FARMER, 10),), cost={1: 175}, on=True),
    }
    technologies = {
        LOOM: Technology("Loom", places=(Place(STABLE, 25),), cost={0: 50}),
        AXE: Technology("Bow Saw", places=(Place(STABLE, 25),), cost={1: 50}),
        104: Technology("Dark Age"),
        1: Technology("", people=1, does=commands),
    }
    ages = (Age("Dark Age", 104),)
    peoples = {"Franks": People(1)}
    return Tree("aoe2-de", "", ages, STABLE, STABLE, FARMER, (FARMER,), things, technologies, peoples)


def unsaid(commands: tuple[Command, ...], *effects: Mapping[str, object]) -> list[str]:
    piece = Piece("Franks", "one", "bonus", {"normal": tuple(effect(each) for each in effects)})
    things = {"Knight": (KNIGHT,), "Archer": (ARCHER,), "Stable": (STABLE,)}
    groups = {"riders": Group(("Riders",), things=("Knight", "Archer"))}
    catalogue = Catalogue({piece.key: piece}, groups, things, {"Loom": (LOOM,), "Bow Saw": (AXE,)}, {})
    return [each.text for each in compare(tree(*commands), catalogue) if each.what == UNSAID]


HP = {"do": "times", "stat": "hit_points", "on": ["Knight"], "value": 1.2}
MORE = Command(5, KNIGHT, -1, 0, 1.2)


@pytest.mark.parametrize(
    ("commands", "said"),
    [
        ((MORE,), []),
        ((MORE, Command(5, ARCHER, -1, 0, 1.2)), ["hit_points x1.2: Archer"]),
        ((MORE, Command(0, KNIGHT, -1, 103, 80)), ["food_cost =80: Knight"]),
        ((MORE, Command(4, STABLE, -1, 107, 5)), ["max_projectiles +5: Stable"]),
        ((MORE, Command(5, ARCHER, -1, 5, 0.5), Command(5, ARCHER, -1, 5, 2)), []),
        ((MORE, Command(5, -1, 0, 101, 1)), []),
        ((MORE, Command(101, AXE, 1, 0, 0), Command(103, AXE, 0, 0, 0)), ["cost of technology: Bow Saw"]),
        ((MORE, Command(1, 92, 1, -1, -50)), ["resource 92 changes"]),
    ],
)
def test_a_command_that_no_effect_covers(commands: tuple[Command, ...], said: list[str]) -> None:
    assert unsaid(commands, HP) == said


def test_what_is_left_out_of_a_list_is_found() -> None:
    piece = {"do": "times", "stat": "hit_points", "on": ["@riders"], "but": ["Archer"], "value": 1.2}
    assert unsaid((MORE, Command(5, ARCHER, -1, 0, 1.2)), piece) == ["hit_points x1.2: Archer"]


def test_a_borrowed_command_speaks_of_a_unit_whose_number_is_high() -> None:
    borrowed = {"bombs": Borrowed((), ((0, "cSetAttribute", 1948, "107", 11.0),))}
    catalogue = Catalogue({}, {}, {}, {}, {}, borrowed=borrowed)

    assert (1948, 107) in spoken(catalogue, tree(), [Effect("as_game", stat="bombs")]).things
