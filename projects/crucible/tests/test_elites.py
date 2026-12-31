"""Which research brings which Elite form is taken from the data of the game, for every unit that has one."""

from dataclasses import replace

from crucible.civs.elites import take
from crucible.civs.load import load
from techtree.tree import Command, Place, Technology, Tree

_PEOPLE, _CASTLE = 17, 82


def test_every_unit_with_an_elite_form_has_its_research() -> None:
    catalogue = load()
    units = [p.versions["normal"] for p in catalogue.pieces.values() if p.slot == "unit"]
    elite = [e.on for effects in units for e in effects if any(name.startswith("Elite ") for name in e.on)]

    assert elite
    assert all(catalogue.elite_of(on) for on in elite)


def test_what_switches_a_unit_on_and_what_upgrades_it_are_found_in_the_tree() -> None:
    catalogue = load()
    only = replace(catalogue, pieces={"huns/tarkan": catalogue.piece("huns/tarkan")})
    base, form = catalogue.things["Tarkan"][0], catalogue.things["Elite Tarkan"][0]
    switched = Technology("", people=_PEOPLE, does=(Command(2, base, 1, -1, 0.0),))
    research = Technology(
        "Elite Tarkan", places=(Place(_CASTLE, 45),), people=_PEOPLE, does=(Command(3, base, form, -1, 0.0),)
    )
    another = Technology("", people=_PEOPLE + 1, does=(Command(2, base, 1, -1, 0.0),))
    tree = Tree("", "", (), 0, 0, 0, (), {}, {1: switched, 2: research, 3: another}, {})

    (found,) = take(tree, only).values()

    assert found["places"] == []  # a tree without the units says nothing about their places

    assert (found["research"], found["made_by"], found["units"], found["at"]) == (2, [1], [base], _CASTLE)
