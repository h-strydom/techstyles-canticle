"""The boons: named by number and group, common or wild, and never more than 80% off."""

import json
import re
from collections.abc import Sequence
from dataclasses import replace
from typing import cast

from run_rules import RULES, opened

from crucible.civs.load import load
from crucible.give import caps
from crucible.give.able import why_not
from crucible.give.commands import commands
from crucible.give.model import Change, Command
from crucible.melee import pool
from crucible.melee.model import Kind, Setup
from crucible.melee.roll import roll
from crucible.run.picks import boons, cards
from crucible.run.rules import Rules

CATALOGUE = load()
BOONS = [each for each in pool.load().modifiers if each.kind is Kind.BOON and not each.wild]


def capped(found: Sequence[Command]) -> list[Command]:
    return caps.capped(found, player=True, population=200)


def test_there_are_at_least_twenty_that_the_script_can_give() -> None:
    assert len(BOONS) >= 20
    assert not [each.id for each in BOONS if why_not(CATALOGUE, each.effects)]


def test_each_leads_with_its_number() -> None:
    for each in BOONS:
        assert re.match(r"[+-]\d+", each.name), each.name
        for effect in each.effects:
            if effect.stat.endswith("_cost") or effect.do == "techs_cost":
                assert effect.value is not None
                assert each.name.startswith(f"-{round(100 * (1 - effect.value))}% cost: "), each.name


def test_every_shipped_boon_says_whether_it_is_common_or_wild() -> None:
    raw = cast("dict[str, list[dict[str, str]]]", json.loads(pool.FILE.read_text(encoding="utf-8")))
    assert {each.get("rarity") for each in raw["modifiers"] if each["kind"] == "boon"} <= {"common", "wild"}
    assert all("rarity" in each for each in raw["modifiers"] if each["kind"] == "boon")


def _wild(count: int) -> Rules:
    made = tuple(replace(BOONS[0], id=f"wild_{n}", wild=True) for n in range(count))
    return replace(RULES, pool=replace(RULES.pool, modifiers=(*RULES.pool.modifiers, *made)))


def test_a_wild_one_is_in_about_every_second_pick_and_never_two() -> None:
    rules = _wild(5)
    wild = 0
    picks = 1000
    run = opened(1, rules).run
    assert run
    seldom = {each.id for each in boons(rules) if each.wild}
    for seed in range(picks):
        found = cards(rules, replace(run, seed=seed, stage=1))
        many = sum(each.id in seldom for each in found)
        assert many <= 1
        assert len(found) == 3
        wild += many
    assert 0.4 * picks < wild < 0.6 * picks


def test_the_grand_melee_rolls_no_wild_one() -> None:
    rules = _wild(20)
    for seed in range(500):
        assert not [b for b in roll(rules.pool, rules.prices, Setup(seed, "hard")).boons if b.id.startswith("wild_")]


def _off(found: Sequence[Command]) -> dict[tuple[str, int, str], float]:
    left: dict[tuple[str, int, str], float] = {}
    for each in found:
        if isinstance(each, Change) and each.value:
            key = (each.effect, each.target, each.what)
            left[key] = left.get(key, 1.0) * each.value
    return left


def test_your_prices_fall_by_80_percent_at_most_over_all_sources() -> None:
    every = [command for boon in BOONS for effect in boon.effects for command in commands(CATALOGUE, effect)]
    stacked = every * 4
    assert min(_off(stacked).values()) < 0.2
    found = capped(stacked)
    assert min(_off(found).values()) >= 0.2 - 1e-6
    assert len(found) == len(stacked)


def test_what_stays_above_the_cap_is_left_as_it_is_and_free_stays_free() -> None:
    one = [Change(0, "cMulAttribute", 4, "103", 0.8), Change(0, "cModifyTech", 1, "cAttrMulFoodCost", 0.0)]
    assert capped(one) == one
