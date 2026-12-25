"""Switches, trunks, limits and plans."""

from collections.abc import Sequence

import invented_tree as c
import pytest

from techtree.limits import Problem, check
from techtree.plan import plan, plan_for
from techtree.rules import Game, Node
from techtree.switches import Switch, by_numbers, made_at, of_player, switch, together
from techtree.tree import FOOD, GOLD, WOOD, Tree, UnknownNameError
from techtree.trunks import falls, forbid, never
from techtree.unread import unread
from techtree.walk import Off, Player, Start


@pytest.fixture
def reds(tree: Tree) -> Player:
    return Player(tree, Game("Reds"))


@pytest.fixture
def blues(tree: Tree) -> Player:
    return Player(tree, Game("Blues"))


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


def test_the_trunk_of_several_things_is_their_building(tree: Tree) -> None:
    cuts = forbid(Player(tree, Game("Reds"), Start(age=1)), _all(tree, "Slinger", "Thrower"))
    assert _names(cuts[0].switches) == ["Range"]
    assert "Sling Master" in cuts[0].falls["people, ships, walls and towers"]


def test_a_thing_with_two_ways_needs_two_switches(tree: Tree, reds: Player) -> None:
    pair = forbid(reds, _all(tree, "Guard"))
    assert ["Fort"] in [_names(cut.switches) for cut in pair]
    assert ["Guard"] not in [_names(cut.switches) for cut in pair]  # The Oath gives some too.
    assert {"Guard", "Oath"} in [set(_names(cut.switches)) for cut in pair]


def test_what_stands_stays_and_more_of_it_is_forbidden(tree: Tree, reds: Player) -> None:
    assert _names(forbid(reds, _all(tree, "Villager"))[0].switches) == ["Villager"]
    start = Start(standing=(c.CENTER, c.VILLAGER, c.OLD_SCOUT))
    assert forbid(Player(tree, Game("Reds"), start), _all(tree, "Center")) == []


def test_another_one_of_what_stands_is_an_open_way(tree: Tree, blues: Player) -> None:
    closed = _all(tree, "Third Age")
    assert "built by villagers" in check(blues, closed, _all(tree, "Center"))[0].text
    assert _names(forbid(blues, _all(tree, "Center"))[0].switches) == ["Center"]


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
    assert "Captive changes nothing: the Reds never have it" in texts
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


def test_what_the_tool_does_not_understand_is_said(tree: Tree, reds: Player, blues: Player) -> None:
    assert unread(reds, Off()) == []
    assert unread(blues, Off()) == ["What Strange Gift does is not known in full: it changes the resource 999."]
    assert unread(blues, together(_all(tree, "Strange Gift"))) == []
    problems = check(blues, _all(tree, "Fort"))
    assert _kinds(problems) == [("unknown", False)]


def test_a_unit_that_others_turn_into_is_an_open_way(tree: Tree, blues: Player) -> None:
    assert switch(tree, "Levy").off.things == {c.LEVY}  # Switching off the other form changes nothing.
    problems = [each for each in check(blues, _all(tree, "Range"), _all(tree, "Levy")) if each.refused]
    assert [each.text for each in problems] == ["He can still have Levy: from Revolt and Villager."]


def test_late_upgrades_alone_are_no_twigs(tree: Tree, blues: Player) -> None:
    late = check(blues, _all(tree, "Sling Master", "Slings", "Far Thrower", "Far Throws"))
    assert "twigs" not in [kind for kind, _ in _kinds(late)]


def test_a_farm_without_a_button_gets_a_note(tree: Tree, blues: Player) -> None:
    assert c.BLUE_FIELD not in blues.reach().things
    texts = " ".join(each.text for each in check(blues, _all(tree, "Field")))
    assert "Blue Field stays on, and no menu has a button for it" in texts


def test_nobody_forbids_what_he_never_has(tree: Tree) -> None:
    greens = Player(tree, Game("Greens"))
    assert forbid(greens, _all(tree, "Sling Master")) == []
    assert [each.name for each in never(greens, _all(tree, "Sling Master", "Thrower"))] == ["Sling Master"]
    assert _names(forbid(greens, _all(tree, "Sling Master", "Thrower"))[0].switches) == ["Thrower"]


def test_a_line_of_units_is_forbidden_as_a_whole(tree: Tree, reds: Player) -> None:
    cuts = [set(_names(cut.switches)) for cut in forbid(reds, _all(tree, "Slinger"))]
    assert {"Slinger"} not in cuts
    assert cuts[0] == {"Slinger", "Sling Master"}


def test_the_first_cut_loses_the_least(tree: Tree, reds: Player) -> None:
    cuts = forbid(reds, _all(tree, "Guard"))
    assert [cut.size for cut in cuts] == sorted(cut.size for cut in cuts)
    assert _names(cuts[0].switches) != ["Second Age"]


@pytest.mark.parametrize("people", ["", "Reds", "Greens", "Blues"])
def test_check_refuses_nothing_that_forbid_names(tree: Tree, people: str) -> None:
    player = Player(tree, Game(people))
    for target in of_player(player):
        for cut in forbid(player, [target]):
            assert not [e.text for e in check(player, cut.switches, [target]) if e.refused], target.name
