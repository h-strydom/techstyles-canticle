"""What the review of the achievements found, each along the way that the player goes."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import battle
from run_rules import RULES, due, opened, won

from crucible.achievements import held
from crucible.achievements.book import achievements
from crucible.achievements.conditions import met
from crucible.field import Field
from crucible.melee import field_map, glory
from crucible.melee.battle_of import battle_of
from crucible.melee.fought import Fought, Swapped, Taken
from crucible.melee.model import Enemy
from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.melee.yours import Yours
from crucible.report import Tally
from crucible.run import progress
from crucible.scenario_file import write
from scenarios.library import Scenario

IN_BATTLE = [each.id for each in achievements() if each.buff.effects or each.buff.upgrades]


def finish(save: Save) -> Save:
    while save.run:
        save = won(save)
    return save


def test_a_run_that_the_deal_made_can_win_home_ground() -> None:
    for seed in range(400):
        save = progress.open_run(due(), RULES, seed)
        assert save.run
        maps = [field_map.spec(each).archetype for each in save.run.battles]
        if max(map(maps.count, maps)) >= 3:
            assert "home_ground" in finish(save).achieved
            return
    pytest.fail("No deal gives a map three times.")


def test_the_own_pieces_in_a_higher_version_are_no_swaps() -> None:
    def cleared(*swaps: Swapped) -> Save:
        last = Fought(battle(difficulty="extreme"), Taken("Goths", swaps), won=True, run=1, cleared=True)
        return Save(run_battles=(last,))

    higher = tuple(Swapped(key, key, "high") for key in "abc")
    others = tuple(Swapped(key, f"other {key}", "normal") for key in "abc")
    assert not met("patchwork", cleared(*higher))
    assert met("patchwork", cleared(*others))


def written(mine: Yours, folder: Path) -> list[object]:
    """Write the scenario of one battle with what is yours, and give what its triggers do."""
    found: list[object] = []

    def look(scenario: Scenario, _: Field) -> None:
        for trigger in scenario.trigger_manager.triggers:
            for each in trigger.effects:
                unit = (each.object_list_unit_id, each.object_list_unit_id_2, each.quantity, each.message)
                found.append((each.effect_type, each.source_player, *unit))

    real = replace(battle(), enemies=(Enemy("Franks", ()),))
    write(battle_of(real, RULES.pool, 7, mine), folder / "battle.aoe2scenario", also=look)
    return found


@pytest.mark.parametrize("name", IN_BATTLE)
def test_every_buff_of_a_battle_is_in_the_scenario_that_is_written(
    name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shown = tuple(replace(each, seen="a match") for each in achievements())
    monkeypatch.setattr(held, "achievements", lambda: shown)
    plain = written(glory.with_upgrades(Yours(), Save()), tmp_path)
    buffed = written(glory.with_upgrades(Yours(), Save(achieved=(name,))), tmp_path)
    assert buffed != plain


def test_the_relic_reaches_a_battle_of_a_run_beside_what_is_worn(monkeypatch: pytest.MonkeyPatch) -> None:
    shown = tuple(replace(each, seen="a match") for each in achievements())
    monkeypatch.setattr(held, "achievements", lambda: shown)
    save = replace(opened(), achieved=("against_the_world",))
    _, mine, _ = progress.as_played(progress.play(save, RULES), RULES)
    assert "relic_in_monastery" in {each.do for each in mine.effects}


def last_battle(save: Save, **more: object) -> Save:
    """Put the open run before its last battle, as it stands after wins that were not kept."""
    assert save.run
    return replace(save, run=replace(save.run, stage=len(save.run.battles) - 1, **more))  # pyright: ignore[reportArgumentType] fields of Run


def test_a_run_won_lower_before_its_battles_were_kept_finishes_no_higher() -> None:
    save = progress.set_difficulty(opened(), "extreme")
    save = won(last_battle(save, easiest="moderate", started=False))
    assert save.runs_finished == 1
    assert "iron_crown" not in save.achieved
    assert "true_colours" not in save.achieved


def test_an_all_in_battle_counts_as_hard_as_it_was_played() -> None:
    save = progress.set_difficulty(opened(), "hardest")
    assert save.run
    save = progress.play(replace(save, run=replace(save.run, all_in=1)), RULES)
    assert save.run
    numbers = Tally({"buildings_lost": 0})
    result = Result(save.run.mark, won=True, difficulty="extreme", report=1, players=(numbers,))
    after, _ = progress.settle(save, result, RULES)
    assert "untouchable" in {each.id for each in held.held(after, frozenset({"buildings_lost"}))}
