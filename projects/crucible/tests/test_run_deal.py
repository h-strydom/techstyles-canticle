"""The five battles of a run: from a seed, rising, the boss last, and only what was seen."""

from dataclasses import replace
from itertools import pairwise

import pytest
from melee_battles import LIVE, POOL, PRICES
from run_rules import RULES, due, opened

from crucible.melee import pool
from crucible.melee.model import Kind, Setup, Side
from crucible.melee.roll import NothingToOfferError, roll
from crucible.melee.worth import worth
from crucible.run import progress
from crucible.run.deal import deal
from crucible.run.rules import Rules, missing

SEEDS = range(60)
DEALT = [deal(RULES, seed) for seed in SEEDS]
TAKES = {each.id for each in POOL.modifiers if each.plan}


def test_a_run_follows_from_its_seed() -> None:
    assert deal(RULES, 3) == DEALT[3]
    assert len({battles for battles, _ in DEALT}) == len(SEEDS)


def test_five_battles_each_weighing_more_than_the_one_before() -> None:
    for battles, _ in DEALT:
        values = [worth(each, PRICES) for each in battles]
        assert len(values) == 5
        assert all(later >= earlier * RULES.run.rise for earlier, later in pairwise(values)), values


def test_the_boss_is_in_the_last_battle_with_his_rule() -> None:
    for battles, name in DEALT:
        boss = next(each for each in RULES.run.bosses if each.id == name)
        last = battles[-1]
        assert last.side is Side.ALONE
        assert last.goal == boss.goal
        assert boss.curse in {curse.id for curse in last.enemies[0].curses}


def test_some_battles_take_a_possibility_and_no_rule_comes_twice() -> None:
    for battles, _ in DEALT:
        taken = [[each.id for each in battle.globals if each.id in TAKES] for battle in battles]
        assert [len(each) for each in taken] == [0, 1, 0, 1, 0]
        assert taken[1] != taken[3]


def test_the_grand_melee_never_takes_a_possibility() -> None:
    for seed in range(1000):
        assert not {each.id for each in roll(LIVE, PRICES, Setup(seed, "hard")).globals} & TAKES


def test_every_rule_names_a_plan_and_stands_in_the_shipped_pool() -> None:
    shipped = [each for each in pool.load().modifiers if each.plan]
    assert {each.id for each in shipped} == TAKES
    assert all(each.kind is Kind.GLOBAL and each.plan for each in shipped)


def test_an_open_run_stays_whatever_is_asked() -> None:
    save = opened(1)
    assert progress.open_run(save, RULES, 2) == save
    assert save.runs == 1


def test_a_run_has_to_be_due_and_test_data_opens_none() -> None:
    with pytest.raises(ValueError, match="due"):
        _ = progress.open_run(due(0), RULES, 1)
    with pytest.raises(NothingToOfferError):
        _ = progress.open_run(due(), Rules(POOL, PRICES, RULES.run, RULES.mixing), 1)


def test_the_difficulty_can_be_set_until_the_run_starts() -> None:
    save = progress.set_difficulty(opened(), "extreme")
    assert save.run
    assert {each.difficulty for each in save.run.battles} == {"extreme"}
    with pytest.raises(ValueError, match="difficulty"):
        _ = progress.set_difficulty(progress.play(save), "easiest")


def test_with_nothing_seen_it_says_how_much_is_missing() -> None:
    empty = Rules(pool.Pool(), PRICES, RULES.run, RULES.mixing)
    said = " ".join(missing(empty))
    assert "3 of 3 enemy civilizations" in said
    assert "boss" in said
    assert "2 of 2 rules" in said
    assert "6 of 6 Boons" in said
    with pytest.raises(NothingToOfferError, match="boss"):
        _ = progress.open_run(due(), empty, 1)


@pytest.mark.parametrize("lost", ["horde", "plan"])
def test_without_the_boss_or_the_rules_there_is_no_run(lost: str) -> None:
    modifiers = tuple(m for m in LIVE.modifiers if not (m.id == lost or (lost == "plan" and m.plan)))
    rules = Rules(replace(LIVE, modifiers=modifiers), PRICES, RULES.run, RULES.mixing)
    with pytest.raises(NothingToOfferError):
        _ = deal(rules, 1)
