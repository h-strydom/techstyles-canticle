"""Potential and Chaos: what a win opens, and what each changes of a battle."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import LIVE, POOL, PRICES, battle
from test_screen import saved, table

from crucible.melee import pool, progress, save_file
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Chosen, Kind, Rolled, Setup, Side
from crucible.melee.roll import roll
from crucible.melee.save import Save

SEEDS = range(300)


def rolled(seed: int, potential: int = 0, chaos: int = 0) -> Rolled:
    return roll(POOL, PRICES, Setup(seed, "moderate", potential, chaos=chaos))


def points(found: Rolled) -> int:
    return sum(each.points for enemy in found.enemies for each in enemy.curses)


def test_five_potential_open_one_chaos() -> None:
    assert [progress.chaos_max(Save(potential_max=top), PRICES) for top in (0, 4, 5, 9, 10)] == [0, 0, 1, 1, 2]


def test_the_levels_change_what_players_get_and_never_who_plays() -> None:
    for seed in SEEDS:
        plain, high = rolled(seed), rolled(seed, 10, 2)
        assert [each.civ for each in plain.enemies] == [each.civ for each in high.enemies]
        assert (plain.side, plain.ally, plain.goal) == (high.side, high.ally, high.goal)


def test_potential_makes_enemies_and_the_ally_stronger() -> None:
    plain, high = [rolled(seed) for seed in SEEDS], [rolled(seed, 6) for seed in SEEDS]
    assert sum(map(points, high)) > sum(map(points, plain))
    helped = [sum(each.points for each in found.ally_gifts) for found in high if found.side is Side.ALLY]
    before = [sum(each.points for each in found.ally_gifts) for found in plain if found.side is Side.ALLY]
    assert sum(helped) > sum(before)


def test_chaos_only_adds_to_what_everybody_and_you_get() -> None:
    plain, wild = [rolled(seed, 5) for seed in SEEDS], [rolled(seed, 5, 3) for seed in SEEDS]
    for one, other in zip(plain, wild, strict=True):
        assert set(one.globals) <= set(other.globals)
        assert set(one.boons) <= set(other.boons)
    assert sum(len(each.globals) + len(each.boons) for each in wild) > sum(
        len(each.globals) + len(each.boons) for each in plain
    )


def test_what_the_ally_gets_goes_into_the_battle() -> None:
    shipped = pool.load()
    gifts = [each for each in shipped.modifiers if each.kind is Kind.CURSE]
    given = Chosen(gifts[0].id, gifts[0].name, 1, 10)
    found = replace(battle(2, Side.ALLY), ally="Franks")
    one, other = (battle_of(each, shipped, 1) for each in (found, replace(found, ally_gifts=(given,))))
    changed = [a.civ for a, b in zip(one.players, other.players, strict=True) if a != b]
    assert changed == ["Franks"]


def test_the_highest_potential_follows_a_win_and_a_chosen_one_stays() -> None:
    top = Save(potential_max=3)
    assert progress.levels(top, PRICES) == (3, 0)
    assert progress.levels(replace(top, potential_max=5), PRICES) == (5, 0)
    low = progress.set_levels(top, LIVE, PRICES, 1, 0)
    assert progress.levels(replace(low, potential_max=5), PRICES) == (1, 0)


@pytest.mark.parametrize(("potential", "chaos"), [(6, 0), (5, 2), (-1, 0), (0, -1)])
def test_a_level_that_is_not_open_is_refused(potential: int, chaos: int) -> None:
    with pytest.raises(ValueError, match="not open"):
        _ = progress.set_levels(Save(potential_max=5), LIVE, PRICES, potential, chaos)


def test_a_win_below_the_highest_opens_nothing() -> None:
    save = progress.start(progress.roll_next(Save(potential_max=3), LIVE, PRICES, Setup(1, "extreme", 2)))
    after, _ = progress.settle(save, progress.Result(save.mark, won=True), PRICES)
    assert after.potential_max == 3


def test_the_table_keeps_its_battle_and_the_save_its_levels(tmp_path: Path) -> None:
    save_file.write(Save(potential_max=10), tmp_path / "save.json")
    melee = table(tmp_path)
    before = melee.screen()
    after = melee.levels(4, 2)
    assert (after.levels.potential, after.levels.chaos, after.levels.chaos_max) == (4, 2, 2)
    assert before.board
    assert after.board
    assert [each.civ for each in before.board.seats] == [each.civ for each in after.board.seats]
    held = saved(tmp_path)
    assert (held.potential, held.chaos) == (4, 2)
    assert held.current
    assert (held.current.potential, held.current.chaos) == (4, 2)
