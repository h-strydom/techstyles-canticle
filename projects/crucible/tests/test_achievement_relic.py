"""Relics: how many a map has, and that no battle puts one into a building."""

from dataclasses import replace
from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from melee_battles import battle
from run_rules import RULES
from test_report_numbers import told
from xs_report import Match

from crucible.achievements import held
from crucible.achievements.book import achievements
from crucible.feats.book import BOOK
from crucible.field import Field
from crucible.melee import glory
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Enemy
from crucible.melee.save import Save
from crucible.melee.yours import Yours
from crucible.scenario_file import write
from scenarios.library import Scenario

RELIC, CARRIER, HELD = 285, 286, 7  # the object, the Monk who carries one, and the player resource


def test_a_relic_in_a_monastery_is_not_free() -> None:
    match = Match((1, 2))
    match.counts |= {(0, RELIC): 3, (1, HELD): 1, (1, CARRIER): 1}  # the game still counts the one inside
    assert match.relics_free() == 2


def test_a_relic_that_a_monk_carries_is_on_the_map() -> None:
    match = Match((1, 2))
    match.holds(100)
    match.counts |= {(0, RELIC): 2, (1, CARRIER): 1}
    match.second(1)
    assert told(match).players[0].numbers["relics_on_map"] == 3


def test_no_written_battle_puts_an_object_into_a_building(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The game closed with its crash window after a trigger had put a Relic into a Monastery (F-0060)."""
    shown = tuple(replace(each, seen="a match") for each in achievements())
    monkeypatch.setattr(held, "achievements", lambda: shown)
    mine = glory.with_upgrades(Yours(), Save(achieved=tuple(each.id for each in shown)))
    effects: list[int] = []

    def look(scenario: Scenario, _: Field) -> None:
        effects.extend(each.effect_type for trigger in scenario.trigger_manager.triggers for each in trigger.effects)

    real = replace(battle(), enemies=(Enemy("Franks", ()),))
    write(battle_of(real, RULES.pool, 7, mine), tmp_path / "battle.aoe2scenario", also=look)
    assert effects
    assert EffectId.CREATE_GARRISONED_OBJECT not in effects


def test_what_no_match_has_shown_is_not_offered() -> None:
    against = next(each for each in achievements() if each.id == "against_the_world")
    assert not held.usable(against, BOOK.seen)
