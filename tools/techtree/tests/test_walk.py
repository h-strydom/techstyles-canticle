"""What a player can reach."""

import invented_tree as c
import pytest

from techtree.rules import FREE, Game, Node
from techtree.tree import Tree, UnknownNameError
from techtree.walk import Off, Player, Reach, Start


def _reach(tree: Tree, people: str = "Reds", off: Off | None = None, start: Start | None = None) -> Reach:
    return Player(tree, Game(people), start).reach(off or Off())


def _off(*things: int) -> Off:
    return Off(things=frozenset(things))


def test_a_player_reaches_the_last_age_and_what_it_brings(tree: Tree) -> None:
    reach = _reach(tree)
    assert reach.age == 2
    assert {c.FORT, c.GUARD, c.THROWER, c.SLING_MASTER, c.RANGE_2} <= reach.things
    assert reach.names()["buildings"] == ("Center", "Range", "Fort", "Shed")


def test_a_building_that_is_off_takes_its_units_with_it(tree: Tree) -> None:
    reach = _reach(tree, off=_off(c.RANGE, c.RANGE_2))
    assert not {c.SLINGER, c.SLING_MASTER, c.THROWER} & reach.things


def test_an_age_needs_two_buildings_and_not_a_certain_one(tree: Tree) -> None:
    assert _reach(tree, off=_off(c.SHED)).age == 0
    standing = (c.CENTER, c.VILLAGER, c.FORT)
    assert _reach(tree, off=_off(c.SHED), start=Start(standing=standing)).age == 2


def test_the_first_form_that_is_off_leaves_the_later_ones(tree: Tree) -> None:
    reach = _reach(tree, off=_off(c.SLINGER))
    assert c.SLINGER not in reach.things
    assert c.SLING_MASTER in reach.things


def test_what_stands_goes_on_working_and_is_not_named_when_it_is_off(tree: Tree) -> None:
    start = Start(standing=(c.CENTER, c.VILLAGER, c.RANGE))
    reach = _reach(tree, off=_off(c.RANGE, c.RANGE_2), start=start)
    assert c.SLINGER in reach.things
    assert "Range" in reach.names()["buildings"]  # The later form of the one that stands.
    first = _reach(tree, off=Off(_off(c.RANGE, c.RANGE_2).things, frozenset({c.AGE_2})), start=start)
    assert "Range" not in first.names()["buildings"]


def test_a_technology_with_a_price_and_no_place_never_happens(tree: Tree) -> None:
    assert c.CAPTIVE not in _reach(tree).things


def test_a_start_in_an_age_does_the_technology_of_that_start(tree: Tree) -> None:
    assert c.CAPTIVE in _reach(tree, start=Start(age=1)).things
    assert c.CAPTIVE not in _reach(tree, start=Start(age=2)).things


def test_a_mode_brings_its_technologies(tree: Tree) -> None:
    assert c.CAPTIVE in Player(tree, Game("Reds", mode=8)).reach().things


def test_what_is_upgraded_in_the_same_moment_is_never_there(tree: Tree) -> None:
    things = _reach(tree).things
    assert c.SCOUT in things
    assert c.OLD_SCOUT not in things


def test_a_civilization_lacks_things_and_has_its_own(tree: Tree) -> None:
    greens = _reach(tree, "Greens")
    assert c.SLINGS not in greens.technologies
    assert c.SHED not in greens.things
    assert greens.age == 0  # Without the Shed it never has two buildings.
    assert {c.THROWER, c.GRAND_RANGE} <= greens.things
    assert c.RANGE not in greens.things


def test_nobody_has_no_bonus_and_lacks_nothing(tree: Tree) -> None:
    nobody = _reach(tree, "")
    assert {c.LEFT, c.RIGHT, c.SLINGS} <= nobody.technologies
    assert c.OATH not in nobody.technologies
    assert Player(tree).reach().things == nobody.things


def test_a_bonus_makes_a_technology_free(tree: Tree) -> None:
    assert _reach(tree).ways[Node("known", c.GRAIN)].how == FREE
    assert _reach(tree, "").ways[Node("known", c.GRAIN)].how != FREE


def test_what_happens_by_itself_can_close_a_way(tree: Tree) -> None:
    assert c.CLOSING not in _reach(tree, "").technologies
    assert c.CLOSING in _reach(tree, "Reds").technologies  # Their bonus keeps it open.
    assert c.CLOSING in Player(tree, Game("", allies=("Reds",))).reach().technologies


def test_choices_that_exclude_each_other(tree: Tree) -> None:
    assert Player(tree).rules.choices() == [(c.LEFT, c.RIGHT)]
    assert Player(tree, Game("Reds")).rules.choices() == []


def test_villagers_found_the_first_center_only(tree: Tree) -> None:
    nomad = Start(standing=(c.VILLAGER,))
    assert _reach(tree, start=nomad).age == 2
    assert _reach(tree, start=Start(standing=(c.VILLAGER,), first_center=False)).age == 0
    assert _reach(tree, off=_off(c.FOUNDATION), start=nomad).age == 0
    assert c.FOUNDATION in _reach(tree).things  # It is a part of the one that stands.


def test_a_center_that_is_off_and_stands_is_not_named(tree: Tree) -> None:
    assert "Center" in _reach(tree).names()["buildings"]


def test_a_finished_start_has_all_technologies_also_of_buildings_that_are_off(tree: Tree) -> None:
    reach = _reach(tree, off=_off(c.FORT), start=Start(age=2, finished=True))
    assert c.OATH in reach.technologies
    assert c.FORT not in reach.things
    assert c.SLING_MASTER in reach.things


def test_an_unknown_civilization(tree: Tree) -> None:
    with pytest.raises(UnknownNameError, match="Reds, Greens"):
        _ = Player(tree, Game("Yellows"))


def test_a_resource_that_the_game_acts_on_brings_a_building(tree: Tree) -> None:
    may = Node("may", c.FOUNDATION)
    assert may not in _reach(tree).ways
    assert may in _reach(tree, "Blues").ways
    assert may not in _reach(tree, "Blues", Off(technologies=frozenset({c.AGE_2}))).ways


def test_a_place_that_is_added_leaves_the_first_one(tree: Tree) -> None:
    for closed in (_off(c.SHED), _off(c.RANGE, c.RANGE_2)):
        start = Start(age=1)
        assert c.THROWER in _reach(tree, "Blues", closed, start).things


def test_a_price_that_goes_away_later_lets_a_technology_happen(tree: Tree) -> None:
    assert c.CAPTIVE in _reach(tree, "Blues").things
    assert c.CAPTIVE not in _reach(tree, "Blues", Off(technologies=frozenset({c.AGE_3}))).things
