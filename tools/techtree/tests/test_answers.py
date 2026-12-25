"""Switches, trunks, limits and plans."""

from collections.abc import Sequence

import invented_tree as c
import pytest

from techtree.limits import Problem, check
from techtree.plan import plan, plan_for
from techtree.rules import Game, Node
from techtree.switches import Switch, by_numbers, made_at, of_player, switch
from techtree.tree import FOOD, GOLD, WOOD, Tree, UnknownNameError
from techtree.trunks import falls, forbid, together
from techtree.walk import Off, Player, Start


@pytest.fixture
def reds(tree: Tree) -> Player:
    return Player(tree, Game("Reds"))


def _all(tree: Tree, *names: str) -> list[Switch]:
    return [switch(tree, name) for name in names]


def _names(many: Sequence[Switch]) -> list[str]:
    return [each.name for each in many]


def test_one_name_is_all_forms_and_the_technology(tree: Tree) -> None:
    assert switch(tree, "range").off.things == {c.RANGE, c.RANGE_2}
    assert switch(tree, "Center").off.things == {c.FOUNDATION}  # The one that stands cannot be built.
    assert switch(tree, "thing:20").off.things == {c.RANGE}
    assert switch(tree, "technology:60").off.technologies == {c.SLINGS}
    with pytest.raises(UnknownNameError, match="Near: Range, Grand Range"):
        _ = switch(tree, "rang")


def test_numbers_of_a_scenario_become_switches(tree: Tree) -> None:
    found = by_numbers(tree, Off(frozenset({c.RANGE, c.BUILDER, 9999}), frozenset({c.SLINGS, c.RANGE_BUILT})))
    assert _names(found) == ["Range", "Slings", "Builder (thing:12)", " (technology:50)"]
    assert found[0].off.things == {c.RANGE}


def test_what_a_building_makes(tree: Tree, reds: Player) -> None:
    assert _names(made_at(reds, switch(tree, "Range"))) == ["Slinger", "Sling Master", "Thrower", "Slings", "Closing"]
    assert "Captive" not in _names(of_player(reds))


def test_the_trunk_of_several_things_is_their_building(tree: Tree, reds: Player) -> None:
    cuts = forbid(reds, _all(tree, "Slinger", "Thrower"))
    assert _names(cuts[0].switches) == ["Range"]
    assert "Sling Master" in cuts[0].falls["people, ships, walls and towers"]


def test_a_thing_with_two_ways_needs_two_switches(tree: Tree, reds: Player) -> None:
    pair = forbid(reds, _all(tree, "Guard"))
    assert ["Fort"] in [_names(cut.switches) for cut in pair]
    assert ["Guard"] not in [_names(cut.switches) for cut in pair]  # The Oath gives some too.
    assert {"Guard", "Oath"} in [set(_names(cut.switches)) for cut in pair]


def test_nothing_forbids_what_stands(tree: Tree, reds: Player) -> None:
    assert forbid(reds, _all(tree, "Villager")) == []


def test_what_falls_against_before(tree: Tree, reds: Player) -> None:
    fort, oath = _all(tree, "Fort", "Oath")
    lost = falls(reds, together([fort, oath]), before=fort.off)
    assert not any(lost.values())


def _kinds(problems: list[Problem]) -> list[tuple[str, bool]]:
    return [(each.kind, each.refused) for each in problems]


def test_a_trunk_has_no_problems(tree: Tree, reds: Player) -> None:
    assert check(reds, _all(tree, "Range")) == []


def test_twigs_are_refused(tree: Tree, reds: Player) -> None:
    all_of_them = check(reds, _all(tree, "Slinger", "Sling Master", "Thrower"))
    assert _kinds(all_of_them)[0] == ("twigs", True)
    assert "Switch off the Range" in all_of_them[0].text
    meant = check(reds, _all(tree, "Slinger", "Sling Master", "Thrower"), meant=_all(tree, "Range"))
    assert "twigs" not in [kind for kind, _ in _kinds(meant)]


def test_a_later_form_is_an_open_way(tree: Tree, reds: Player) -> None:
    unit = check(reds, _all(tree, "Slinger"))
    assert _kinds(unit) == [("open", True)]
    assert "Sling Master" in unit[0].text
    building = check(Player(tree, Game("Reds"), Start(age=1)), _all(tree, "thing:20"))
    assert "Range (thing:21)" in building[0].text


def test_a_second_way_is_open(tree: Tree, reds: Player) -> None:
    problems = check(reds, _all(tree, "Guard"))
    assert _kinds(problems) == [("open", True)]
    assert "given for Oath" in problems[0].text
    assert "made at the Range" in check(reds, _all(tree, "Fort"), _all(tree, "Thrower"))[0].text


def test_limits_that_change_nothing_are_named(tree: Tree, reds: Player) -> None:
    problems = check(reds, _all(tree, "Range", "Thrower", "Left Hand", "Captive"))
    texts = " ".join(each.text for each in problems)
    assert "Thrower changes nothing: it falls with the Range" in texts
    assert "Left Hand changes nothing: the Reds never have it" in texts
    assert "Captive changes nothing: nobody can have it from this start" in texts
    assert not any(each.refused for each in problems)


def test_two_that_fall_only_together(tree: Tree, reds: Player) -> None:
    problems = check(reds, _all(tree, "Fort", "Shed", "Second Age"))
    assert "Fort changes nothing: it falls with the" in " ".join(each.text for each in problems)


def test_what_stands_or_is_known_gets_a_note(tree: Tree) -> None:
    start = Start(age=1, standing=(c.CENTER, c.VILLAGER, c.RANGE))
    problems = check(Player(tree, Game("Reds"), start), _all(tree, "Range", "Second Age", "Center"))
    assert ("open", True) not in _kinds(problems)
    assert [each.text.split(" is off")[0] for each in problems if each.kind == "stands"] == [
        "Center",
        "Range",
        "Second Age",
    ]


def test_the_way_has_all_steps_with_cost_and_time(reds: Player) -> None:
    way = plan(reds, [Node("have", c.THROWER)])
    assert way
    assert [step.rule.gives.number for step in way.steps] == [c.RANGE, c.SHED, c.AGE_2, c.THROWER]
    assert way.cost == {FOOD: 445, WOOD: 90}
    assert way.seconds == 20 + 100 + 9


def test_a_way_counts_what_its_own_steps_make_cheaper(reds: Player) -> None:
    way = plan(reds, [Node("known", c.GRAIN), Node("have", c.THROWER)])
    assert way
    assert way.steps[-1].cost == {FOOD: 22}  # Half of 45 after Grain, which is free for them.


def test_a_way_around_what_is_off(tree: Tree, reds: Player) -> None:
    guard = [Node("have", c.GUARD)]
    way = plan(reds, guard, together(_all(tree, "Guard")))
    assert way
    assert [step.rule.gives.number for step in way.steps][-1] == c.OATH
    assert way.cost.get(GOLD) == 200
    assert plan(reds, guard, together(_all(tree, "Fort"))) is None


def test_a_way_takes_the_form_that_comes_first(tree: Tree, reds: Player) -> None:
    way = plan_for(reds, _all(tree, "Range", "Shed"))
    assert way
    assert way.cost == {WOOD: 90}
    assert plan_for(reds, _all(tree, "Range", "Captive")) is None


def test_every_way_has_its_steps_in_order(reds: Player) -> None:
    for each in of_player(reds):
        way = plan_for(reds, [each])
        assert way
        assert all(step.begins <= step.ends for step in way.steps)
        assert way.seconds == max((step.ends for step in way.steps), default=0)
