"""Writes one objective for each goal of a mission, with its watchers and counters."""

import math
import re
from functools import lru_cache
from pathlib import Path
from typing import cast

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions import scouting
from ror_missions.comfort import switched_on
from ror_missions.command import main
from ror_missions.conversion import left_out, new_object, new_terrain
from ror_missions.ending import end
from ror_missions.goals import you
from ror_missions.ground import without_spots_of_road
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import _tell, short_name, wanted  # pyright: ignore[reportPrivateUsage] the texts alone
from ror_missions.names import object_name
from ror_missions.objectives import goal_lines, points, short, table
from ror_missions.original_files import kept_texts
from ror_missions.reach import Ground, changed_ways, pieces
from ror_missions.scouting import SEEN_FROM
from scenarios.library import Scenario, Trigger, blank, opened

DISCOVERY = 10
ADD = 2


@lru_cache(maxsize=4)  # A scenario takes more than 10 MB, so not all of them stay.
def _built(name: str) -> Scenario:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    original, comfort = load(mission), switched_on()
    made = wanted(original, name, comfort)
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    scenario = blank()
    reader = end(scenario, made, {thing.id: thing.id for thing in things}, name, comfort)
    _tell(scenario, made, kept_texts(KEPT), name, reader)
    return scenario


def _objectives(name: str) -> list[Trigger]:
    return [each for each in _built(name).trigger_manager.triggers if each.display_as_objective and each.enabled]


def _names() -> list[str]:
    return [short_name(mission) for mission in all_missions(KEPT)]


def test_the_table_names_lines_and_conditions_that_every_mission_has() -> None:
    texts = kept_texts(KEPT)
    assert set(table()) == set(_names())
    for mission in all_missions(KEPT):
        name, original = short_name(mission), load(mission)
        known, lines = table()[name], goal_lines(texts[original.messages[0]])
        conditions = list(dict.fromkeys(you(original).conditions))
        goals = [goal["line"] for goal in known["goals"]]
        header = [known["header"]] if "header" in known else []
        hints = known.get("hints", [])
        assert not set(goals) & set(hints), name  # A goal is no hint.
        assert all(0 <= line < len(lines) for line in [*goals, *header, *hints]), name
        seen = {number for goal in known["goals"] for number in goal.get("conditions", [])}
        assert seen <= set(range(len(conditions))), name
        if not any("fallen" in goal for goal in known["goals"]):
            assert seen == set(range(len(conditions))), name  # Nothing that wins is left out.


@pytest.mark.parametrize("name", ["ascent-of-egypt-1", "glory-of-greece-4", "the-rise-of-rome-1"])
def test_each_goal_is_an_objective_of_its_own_with_the_original_words(name: str) -> None:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    lines = goal_lines(kept_texts(KEPT)[load(mission).messages[0]])
    goals = table()[name]["goals"]
    for each, goal in zip(_objectives(name)[: len(goals)], goals, strict=True):  # Ours stand below them.
        original = lines[goal["line"]].removeprefix("•").strip()
        if "says" in goal:  # Its number stands on the screen, and the original below it in the full list.
            assert each.description == f"{each.short_description}\n{original}"
        else:
            assert each.short_description == f"+ {short(original)}"


def test_the_screen_has_the_short_words() -> None:
    assert short("• Capture the Spartan baggage train (represented by four Artifacts).") == (
        "Capture the Spartan baggage train."
    )
    assert short("Build a Wonder. To do this you must:") == "Build a Wonder."


def test_points_that_are_no_goals_stand_first_in_the_hints() -> None:
    hints = _built("ascent-of-egypt-1").message_manager.hints
    assert hints.startswith("• Your Town Center supports only 4 villagers\n• Houses cost 30 wood each\n")
    assert "must build 1 House" not in hints  # The hints of the original say it already.
    assert "• " not in _objectives("ascent-of-egypt-1")[0].description


def test_the_goals_of_hunting_and_the_dawn_of_an_age() -> None:
    assert [each.short_description for each in _objectives("ascent-of-egypt-1")] == [
        "+ <Villagers>/7 villagers trained"
    ]
    assert len(_objectives("ascent-of-egypt-4")) == 3


# Each kind that counts, by its ids of all ages, and how many the Fujiwara have at the start.
FUJIWARA = {
    "Siege Workshop": ((49, 150), 1),
    "Docks": ((45, 47, 51, 133), 3),
    "Stable": ((86, 101, 153), 1),
    "Archery Range": ((10, 14, 87), 1),
    "Barracks": ((12, 20, 132, 498), 1),
    "Town Center": ((71, 109, 141, 142, 484, 597, 617, 621), 1),
}


def _play(standing: dict[int, int], values: dict[int, int], off: set[int]) -> None:
    """Run the triggers that count over so many buildings of the Fujiwara, by id."""
    for each in _built("yamato-8").trigger_manager.triggers:
        kinds = {condition.condition_type for condition in each.conditions}
        if each.trigger_id in off or not each.enabled or kinds != {ConditionId.OWN_FEWER_OBJECTS}:
            continue
        if all(standing.get(condition.object_list, 0) <= condition.quantity for condition in each.conditions):
            off.add(each.trigger_id)
            for effect in each.effects:
                if effect.effect_type == EffectId.CHANGE_VARIABLE:
                    assert effect.operation == ADD  # What was gone once stays counted.
                    values[effect.variable] = values.get(effect.variable, 0) + int(effect.quantity)
                else:
                    assert effect.effect_type == EffectId.DEACTIVATE_TRIGGER
                    off.add(effect.trigger_id)


def _line(kind: str) -> Trigger:
    (line,) = (each for each in _objectives("yamato-8") if each.short_description.endswith(f"{kind} destroyed"))
    return line


@pytest.mark.parametrize(("kind", "form"), [(kind, form) for kind, (forms, _) in FUJIWARA.items() for form in forms])
def test_each_kind_of_the_revolt_has_a_line_that_counts_what_of_it_is_gone(kind: str, form: int) -> None:
    """The owner: "Docks, market goverment centre don't count". Three Docks stood, and one that fell showed nothing."""
    there = FUJIWARA[kind][1]
    (done,) = _line(kind).conditions
    assert done.quantity == there
    assert _line(kind).short_description.startswith("+ <")
    standing = {forms[0]: count for forms, count in FUJIWARA.values()}
    del standing[FUJIWARA[kind][0][0]]
    values: dict[int, int] = {}
    off: set[int] = set()
    for left in range(there, -1, -1):
        _play(standing | {form: left}, values, off)
        assert values.get(done.variable, 0) == there - left
    _play(standing | {form: there}, values, off)  # They build again.
    assert values[done.variable] == there


def test_the_revolt_is_won_when_every_kind_was_gone_once() -> None:
    triggers = _built("yamato-8").trigger_manager.triggers
    (won,) = (each for each in triggers if each.name.endswith("wins: all 6 kinds are gone"))
    assert {(each.variable, each.quantity) for each in won.conditions} == {
        (condition.variable, condition.quantity) for kind in FUJIWARA for condition in _line(kind).conditions
    }
    assert len(won.conditions) == len(FUJIWARA)
    assert [each.effect_type for each in won.effects] == [EffectId.DECLARE_VICTORY]


def test_a_goal_that_can_be_undone_waits_anew() -> None:
    triggers = _built("glory-of-greece-4").trigger_manager.triggers
    hector, _, treasure, *_ = _objectives("glory-of-greece-4")
    assert [each.effect_type for each in hector.effects] == []  # Nobody comes back from the dead.
    (undone,) = (each for each in triggers if each.name == f"{treasure.name}: undone")
    assert not undone.enabled
    assert [(each.condition_type, each.inverted == 1) for each in undone.conditions] == [
        (ConditionId.CAPTURE_OBJECT, True)
    ]
    assert [each.trigger_id for each in treasure.effects] == [undone.trigger_id]
    assert [each.trigger_id for each in undone.effects] == [treasure.trigger_id]


def test_a_counter_goes_up_and_down() -> None:
    triggers = _built("ascent-of-egypt-1").trigger_manager.triggers
    changes = [
        (effect.quantity, effect.operation)
        for each in triggers
        if each.name.startswith("Villagers counted")
        for effect in each.effects
        if effect.effect_type == EffectId.CHANGE_VARIABLE
    ]
    assert changes == [(1, 2), (1, 3)] * 7


def test_a_discovery_is_told_at_once() -> None:
    triggers = _built("ascent-of-egypt-3").trigger_manager.triggers
    told = [each for each in triggers if any("<Discoveries>/5" in (e.message or "") for e in each.effects)]
    assert len(told) == 5
    # The ruins stay, and take the colour of who finds them.
    assert not [e for each in triggers for e in each.effects if e.effect_type == EffectId.REMOVE_OBJECT]


@pytest.mark.parametrize("name", ["ascent-of-egypt-3", "enemies-of-rome-1"])
def test_the_ruins_of_a_discovery_cut_no_way_and_can_be_reached_from_every_side(name: str) -> None:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    original = load(mission)
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    found = [thing for thing in things if thing.kind == DISCOVERY]
    rome = [(new_object(thing.kind), thing.x, thing.y) for thing in things if not left_out(thing.kind)]
    ground = bytes(new_terrain(kind) for kind in without_spots_of_road(original.terrain, original.width))
    before = Ground("original", original.width, original.terrain, [(each.kind, each.x, each.y) for each in things])
    after = Ground("rome", original.width, ground, rome)
    assert not [line for line in changed_ways(before, after) if line.startswith("cut off")]
    was, now = pieces(before, "foot"), pieces(after, "foot")
    for thing in found:

        def stands(opened: list[int], side: tuple[int, int], far: int, at: tuple[int, int]) -> bool:
            """Say whether feet can stand on one side of the middle, 2 to `far` tiles from it."""
            places = [
                (at[0] + side[0] * out + side[1] * along, at[1] + side[1] * out + side[0] * along)
                for out in range(2, far + 1)
                for along in range(-far, far + 1)
            ]
            return any(
                0 <= x < original.width and 0 <= y < original.height and opened[y * original.width + x] >= 0
                for x, y in places
            )

        at = (int(thing.x), int(thing.y))
        sides = ((1, 0), (-1, 0), (0, 1), (0, -1))
        lost = [side for side in sides if stands(was, side, 2, at) and not stands(now, side, SEEN_FROM, at)]
        assert lost == [], (name, at)


@pytest.fixture(scope="module", name="name", params=_names())
def _each_mission(request: pytest.FixtureRequest) -> str:
    """Name each mission once: pytest then runs its tests one after the other, while its scenario is still there."""
    return cast("str", request.param)


def test_every_objective_has_something_that_completes_it(name: str) -> None:
    assert _objectives(name), name
    for each in _objectives(name):
        assert each.conditions, each.name
        unmarked = each.header or "Alternatively" in each.description or "<Lower Egypt food>" in each.description
        assert unmarked or each.description.startswith(("+ ", "- ")), each.description


def test_makes_the_test_of_the_forms(tmp_path: Path) -> None:
    assert main(["goals", str(tmp_path / "made")]) == 0
    rome, aoe2 = sorted((tmp_path / "made").iterdir(), reverse=True)
    for path in (rome, aoe2):
        shown = [each.short_description for each in opened(path).trigger_manager.triggers if each.display_as_objective]
        assert {"+ A plus", "+ I two Houses", "+ J Houses: <Houses> of 3", "- L 0 of 3 Houses"} <= set(shown)
    assert main(["goals", str(tmp_path / "made")]) == 2


def test_no_two_variables_of_a_mission_have_one_name(name: str) -> None:
    names = [each.name for each in _built(name).trigger_manager.variables]
    assert len(names) == len(set(names)), names


def test_alexander_has_his_goal_also_when_the_wonders_are_gone() -> None:
    triggers = _built("glory-of-greece-8").trigger_manager.triggers
    gone = [
        each
        for each in triggers
        if each.name.endswith(": is so")
        and [condition.condition_type for condition in each.conditions]
        == [ConditionId.OWN_FEWER_OBJECTS] * 3 + [ConditionId.VARIABLE_VALUE] * 4  # Two, by two.
    ]
    assert gone
    assert {condition.source_player for condition in gone[0].conditions[:3]} == {2, 3, 4}


def test_a_counter_of_what_is_destroyed_says_so() -> None:
    (centers,) = _objectives("glory-of-greece-5")
    assert centers.short_description == "+ <Government Centers destroyed>/3 Luwian Government Centers destroyed"


def test_the_scout_comes_as_near_as_the_trigger_sees() -> None:
    assert scouting.SEEN_FROM == SEEN_FROM


def test_a_number_stands_first_and_every_counter_has_its_place() -> None:
    """The owner, 2026-12-27: "having the number first makes checking progress easier"."""
    for mission, entry in table().items():
        assert entry.get("counter", {}).get("says", "{}").startswith("{}"), mission
        for goal in entry["goals"]:
            counters = len(goal.get("count", [])) + len([name for name in goal.get("each", []) if name])
            counters += "kinds" in goal
            says = goal.get("says", "")
            assert says.count("{}") == counters, mission
            assert says.startswith("{}") == bool(counters), mission


def test_a_wonder_of_the_world_has_one_goal() -> None:
    """The owner, 2026-12-27: its objective "should just be 'build a wonder'". The way there is told in the hints."""
    (goal,) = _objectives("ascent-of-egypt-11")
    assert goal.short_description.rstrip(".").lower() == "+ build a wonder"
    texts = kept_texts(KEPT)
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == "ascent-of-egypt-11")
    told = " ".join(points("ascent-of-egypt-11", texts[load(mission).messages[0]]))
    assert "Iron Age" in told
    assert "1000" in told or "1,000" in told


LONGEST_LINE = 65  # Letters of an objective on the screen.


@pytest.mark.parametrize("name", _names())
def test_no_line_on_the_screen_is_too_long(name: str) -> None:
    """The line of Fujiwara Revolts named six buildings and had 86 letters."""
    for each in _built(name).trigger_manager.triggers:
        if each.display_on_screen:
            shown = re.sub(r"<[^>]*>", "0", each.short_description)
            assert max(map(len, shown.splitlines() or [""])) <= LONGEST_LINE, shown


@pytest.mark.parametrize("name", _names())
def test_no_trigger_says_own_fewer_with_the_flag_not(name: str) -> None:
    """The game reads that condition as if the flag were not there (F-0050), so "0/6 destroyed" was taken back."""
    said = [
        trigger.name
        for trigger in _built(name).trigger_manager.triggers
        for condition in trigger.conditions
        if condition.condition_type == ConditionId.OWN_FEWER_OBJECTS and condition.inverted == 1
    ]
    assert said == []


def test_the_dock_of_ave_caesar_that_does_not_count_is_told() -> None:
    """The original names eight of the nine enemy Docks. "All enemy Docks" hid which one is free (#4431)."""
    original = load(next(each for each in all_missions(KEPT) if short_name(each) == "ave-caesar-1"))
    targets = {condition.target for condition in you(original).conditions}
    (caesar,) = you(original).objects
    docks = [thing for thing in original.players[3].objects if object_name(thing.kind) == "Dock"]
    nearest = min(docks, key=lambda dock: math.dist((dock.x, dock.y), (caesar.x, caesar.y)))
    assert [dock.id for dock in docks if dock.id not in targets] == [nearest.id]
    goal = _objectives("ave-caesar-1")[0]
    assert "Cilician" in goal.short_description
    assert "nearest" in goal.description


def test_the_forces_of_the_metaurus_are_told_apart_as_whole_players() -> None:
    """A part of a force that falls moves no count, and the text named neither force (#4431)."""
    goal = _objectives("the-rise-of-rome-4")[0]
    for name in ("Hannibal", "Hasdrubal"):
        assert name in goal.short_description
    assert "whole" in goal.description
    assert "Wonder that stands" in goal.short_description  # One that is only begun does not win.
