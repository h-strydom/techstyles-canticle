"""The two short matches for numbers and buffs: tried on the model, as far as a model goes."""

import math
from collections.abc import Callable
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from report_files import written
from xs_checker import judged
from xs_report import function_of

from crucible import buff_match, number_match, report
from scenarios.library import Scenario, opened

SIGHT = 11  # tiles: no Castle shoots and no Champion looks further


def checked(scenario: Scenario, folder: Path) -> str:
    text = "\n".join(str(each.message) for each in scenario.trigger_manager.triggers[0].effects)
    script = folder / "match.xs"
    _ = script.write_text(text, encoding="utf-8")
    assert judged(script).returncode == 0
    return text


def effects_of(scenario: Scenario, kind: EffectId) -> list[tuple[int, int]]:
    """Give player and object or research of each effect of one kind."""
    return [
        (each.source_player, each.technology if kind == EffectId.INITIATE_RESEARCH else each.object_list_unit_id)
        for trigger in scenario.trigger_manager.triggers
        for each in trigger.effects
        if each.effect_type == kind
    ]


def test_in_the_numbers_match_nothing_of_theirs_is_in_reach_of_yours_but_what_is_meant(tmp_path: Path) -> None:
    scenario = opened(number_match.write(tmp_path))
    units = scenario.unit_manager
    shooting = [each for each in units.get_player_units(1) if each.unit_const in (82, 109)]
    champions = [each for each in units.get_player_units(1) if each.unit_const == 567]
    villagers = [each for each in units.get_player_units(2) if each.unit_const == 83]
    theirs = [*villagers, *(each for each in units.get_player_units(2) if each.unit_const == 70)]
    assert min(math.dist((a.x, a.y), (b.x, b.y)) for a in shooting for b in theirs) > SIGHT
    assert min(math.dist((a.x, a.y), (b.x, b.y)) for a in champions for b in villagers) > SIGHT
    assert effects_of(scenario, EffectId.TRAIN_UNIT) == [(1, 8)]
    assert len(effects_of(scenario, EffectId.TASK_OBJECT)) == 6
    assert "rule numbersSay" in checked(scenario, tmp_path)


def test_the_reader_of_the_numbers_match_says_what_is_as_expected() -> None:
    def content(you: dict[str, int], them: dict[str, int]) -> bytes:
        players = ((1, 1, 0, -1), (2, 1, 0, -1))
        return written(number_match.MARK, 90, 0, players, numbers=[you, them], version=report.VERSION)

    right: list[dict[str, int]] = [
        {str(name): value for name, value in zip(number_match.NUMBERS, each, strict=True)}
        for each in number_match.EXPECTED
    ]
    assert not [line for line in number_match.read(content(*right)) if "NOT" in line]
    wrong = {**right[0], "conversions": 0}
    assert [line.split(":")[0] for line in number_match.read(content(wrong, right[1])) if "NOT" in line] == [
        "conversions"
    ]


def test_both_of_the_buffs_match_get_the_same_orders(tmp_path: Path) -> None:
    scenario = opened(buff_match.write(tmp_path))
    for kind in (EffectId.TRAIN_UNIT, EffectId.INITIATE_RESEARCH, EffectId.TASK_OBJECT):
        found = effects_of(scenario, kind)
        assert [what for player, what in found if player == 1] == [what for player, what in found if player == 2]
        assert found
    assert "rule matchSays" in checked(scenario, tmp_path)


def test_the_script_of_the_buffs_match_notes_the_second_at_which_each_is_done() -> None:
    state = {"now": 1}
    counts: dict[tuple[int, object], int] = {(1, "v"): 4, (2, "v"): 4, (1, 125): 1, (2, 125): 0}
    ages = {1: 2, 2: 2}
    researched: set[int] = set()
    text = buff_match.script((10, 11))
    names = {line.split()[1] for line in text.splitlines() if line.startswith("int match")}
    space: dict[str, object] = dict.fromkeys(names, 0)

    def game_time() -> int:
        return state["now"]

    def object_count(player: int, kind: object) -> int:
        return counts.get((player, kind), 0)

    def tech_state(_: int, player: int) -> int:
        return int(player in researched)

    def attribute(player: int, _: str) -> int:
        return ages[player]

    space |= {
        "xsGetGameTime": game_time,
        "xsGetObjectCount": object_count,
        "xsGetTechState": tech_state,
        "xsPlayerAttribute": attribute,
        "cVillagerClass": "v",
        "cTechStateDone": 1,
        "cAttributeCurrentAge": "age",
    }
    exec(function_of(text, "matchLook", names), space)
    look = cast("Callable[[], None]", space["matchLook"])
    for now, change in ((3, None), (25, (1, "v")), (30, (2, "v")), (40, (1, 125))):
        state["now"] = now
        if change:
            counts[change] = counts.get(change, 0) + 1
        look()
    researched.add(2)
    ages[1] = 3
    state["now"] = 160
    look()
    state["now"] = 200
    look()  # nothing is noted twice
    found = {name: space[name] for name in names if "At" in name and space[name]}
    assert found == {
        "matchVillagerAt1": 25,
        "matchVillagerAt2": 30,
        "matchMonkAt1": 40,
        "matchFletchingAt2": 160,
        "matchImperialAt1": 160,
    }
