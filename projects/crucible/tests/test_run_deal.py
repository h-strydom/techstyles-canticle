"""The five battles of a run: one theme, from a seed, rising, the boss last, and only what was seen."""

from dataclasses import replace
from itertools import pairwise

import pytest
from melee_battles import LIVE, POOL, PRICES
from run_rules import RULES, due, only, opened

from crucible.civs.load import load
from crucible.melee import pool
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Kind, Rolled, Setup, Side
from crucible.melee.roll import NothingToOfferError, roll
from crucible.melee.worth import worth
from crucible.run import progress
from crucible.run.deal import deal
from crucible.run.rules import Rules, known, lacking, missing
from crucible.run.themes import Theme

SEEDS = range(2000)
DEALT = [deal(RULES, seed) for seed in SEEDS]
TAKES = {each.id for each in pool.load().modifiers if each.plan}
CURSES = {each.id for each in RULES.pool.modifiers if each.kind is Kind.CURSE}
THEMES = ("horde", "iron_riders", "rain_of_arrows", "walls_of_stone", "lean_years")


def _everyone(battle: Rolled) -> list[dict[str, int]]:
    """Give the modifiers of each enemy of a battle, with their levels."""
    shared = {each.id: each.level for each in battle.globals}
    return [shared | {each.id: each.level for each in enemy.curses} for enemy in battle.enemies]


def _keeps_to(theme: Theme, battles: tuple[Rolled, ...]) -> None:
    before: dict[str, int] = {}
    for place, battle in enumerate(battles):
        assert battle.side is Side.ALONE
        assert not battle.ally
        assert not battle.boons
        assert {enemy.civ for enemy in battle.enemies} <= set(theme.civs)
        assert len({enemy.civ for enemy in battle.enemies}) == len(battle.enemies)
        for name, value in battle.dials:
            assert value in theme.dials[name]
        assert {name for name, _ in battle.dials} == set(theme.dials)
        added = {each.id: each.level for each in theme.curses[place]}
        want = dict.fromkeys(theme.holds, 1) | added
        leads = {each.id: each.level for each in theme.boss.curses} if place == len(battles) - 1 else {}
        for number, has in enumerate(_everyone(battle)):
            extra = leads if number == 0 else {}
            assert has == {key: max(want.get(key, 0), extra.get(key, 0)) for key in want | extra}
        # Nothing that stood in an earlier battle is gone or weaker: no battle asks for the opposite.
        assert all(want.get(key, 0) >= level for key, level in before.items()), (theme.id, place)
        before = want


def test_thousands_of_runs_keep_to_their_one_theme() -> None:
    for theme, battles in DEALT:
        _keeps_to(theme, battles)


def test_every_theme_is_rolled() -> None:
    assert {theme.id for theme, _ in DEALT} == set(THEMES)


def test_a_run_follows_from_its_seed() -> None:
    assert deal(RULES, 3) == DEALT[3]
    assert len({battles for _, battles in DEALT}) == len(SEEDS)


def test_five_battles_each_weighing_more_than_the_one_before() -> None:
    for theme, battles in DEALT:
        values = [worth(each, PRICES) for each in battles]
        assert len(values) == 5
        assert all(later >= earlier * RULES.run.rise for earlier, later in pairwise(values)), (theme.id, values)


def test_the_boss_is_in_the_last_battle_with_his_goal_and_curses() -> None:
    for theme, battles in DEALT:
        last = battles[-1]
        assert last.goal == theme.boss.goal
        assert {each.id for each in theme.boss.curses} <= {each.id for each in last.enemies[0].curses}


def test_maps_and_goals_vary_within_a_theme() -> None:
    for name in THEMES:
        battles = [battle for theme, run in DEALT if theme.id == name for battle in run[:-1]]
        assert {battle.goal for battle in battles} == {"conquer", "king", "raze"}
        assert len({battle.seed for battle in battles}) > 100


@pytest.mark.parametrize("name", THEMES)
def test_every_battle_of_a_theme_can_be_written_with_its_map(name: str) -> None:
    for seed in range(2):
        theme, battles = deal(only(name), seed)
        for battle in battles:
            written = battle_of(battle, RULES.pool, 1)
            assert written.field().size > 0
            for dial, value in battle.dials:
                assert dict(written.dials).get(dial, value) == value
        assert theme.id == name


def test_the_themes_hold_together_as_data() -> None:
    catalogue, offered = load(), known(RULES.pool)
    pieces = {(each.civ, each.id) for each in catalogue.pieces.values()}
    assert tuple(each.id for each in RULES.themes) == THEMES
    for theme in RULES.themes:
        assert set(theme.pieces.items()) <= pieces, theme.id
        assert len(theme.civs) >= 8
        assert len(theme.curses) == len(RULES.run.rungs)
        assert len({answer.kind for answer in theme.answers if answer.common}) >= 2, theme.id
        for curse in (*theme.boss.curses, *(curse for battle in theme.curses for curse in battle)):
            assert curse.id in CURSES
            assert 1 <= curse.level <= offered[curse.id].levels
        assert set(theme.holds) <= set(offered)
        assert not set(theme.holds) & TAKES  # none takes anything away from the player so far


def test_a_rule_that_takes_something_stands_in_all_five_or_not() -> None:
    horde = next(each for each in RULES.themes if each.id == "horde")
    rules = replace(RULES, themes=(replace(horde, holds=(*horde.holds, "no_walls")),))
    for seed in range(20):
        for battle in deal(rules, seed)[1]:
            assert [each.id for each in battle.globals] == ["no_walls"]


def test_the_grand_melee_never_takes_a_possibility() -> None:
    for seed in range(1000):
        assert not {each.id for each in roll(LIVE, PRICES, Setup(seed, "hard")).globals} & TAKES


def test_an_open_run_stays_whatever_is_asked() -> None:
    save = opened(1)
    assert progress.open_run(save, RULES, 2) == save
    assert save.runs == 1


def test_a_run_has_to_be_due_and_test_data_opens_none() -> None:
    with pytest.raises(ValueError, match="due"):
        _ = progress.open_run(due(0), RULES, 1)
    with pytest.raises(NothingToOfferError):
        _ = progress.open_run(due(), replace(RULES, pool=POOL), 1)


def test_the_difficulty_can_be_set_until_the_run_starts() -> None:
    save = progress.set_difficulty(opened(), "extreme")
    assert save.run
    assert {each.difficulty for each in save.run.battles} == {"extreme"}
    with pytest.raises(ValueError, match="difficulty"):
        _ = progress.set_difficulty(progress.play(save, RULES), "easiest")


def test_with_nothing_seen_it_says_what_each_theme_lacks() -> None:
    empty = Rules(pool.Pool(), PRICES, RULES.run)
    said = " ".join(missing(empty))
    assert "The Horde" in said
    assert "Lean Years" in said
    assert "boss" in said
    assert "Boons" in said
    with pytest.raises(NothingToOfferError, match="boss"):
        _ = progress.open_run(due(), empty, 1)


def test_only_a_theme_that_was_seen_whole_is_rolled() -> None:
    modifiers = tuple(each for each in RULES.pool.modifiers if each.id != "horde")
    rules = replace(RULES, pool=replace(RULES.pool, modifiers=modifiers))
    assert lacking(rules, rules.themes[0])
    assert missing(rules) == ()
    assert "horde" not in {deal(rules, seed)[0].id for seed in range(50)}


def test_a_few_seen_civilizations_are_enough_for_a_theme() -> None:
    seen = ("Goths", "Vikings", "Japanese")
    opponents = tuple(each for each in RULES.pool.opponents if each.civ in seen)
    rules = replace(RULES, pool=replace(RULES.pool, opponents=opponents))
    theme, battles = deal(rules, 1)
    assert theme.id == "horde"
    _keeps_to(theme, battles)
