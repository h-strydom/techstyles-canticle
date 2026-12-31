"""A wave before a closed wall breaks it: the user, 2026-12-30: "destroy the walls then the towers ... Archers should
focus the towers or units behind the walls. If they can path through to get to the towers they should" (#4335).

The rules of a script run here on a model of one wave (breach_model.py).
"""

import pytest
from breach_model import ARCHER, HOUSE, INFANTRY, TOWER, VILLAGER, WALL, Man, Spot, Wave


def _men(*places: Spot) -> list[Man]:
    """Give a wave of as many as there are places, hand fighters and archers in turn."""
    return [Man(ARCHER if place % 2 else INFANTRY, at) for place, at in enumerate(places)]


def _closed() -> Wave:
    """Stand a wave before a wall with a tower and a villager behind it."""
    wave = Wave(men=_men((69, 60), (68, 61)), walls={(70, y) for y in range(50, 71)})
    wave.towers, wave.villagers = {(73, 60)}, {(74, 58)}
    return wave


def _of(wave: Wave, told: dict[int, int], kind: int) -> set[int]:
    return {what for man, what in told.items() if wave.men[man].kind == kind}


def test_those_who_fight_by_hand_break_the_wall_and_those_who_shoot_leave_it() -> None:
    wave = _closed()
    told = wave.passes(4)
    assert _of(wave, told, INFANTRY) == {WALL}
    assert _of(wave, told, ARCHER) == {TOWER}


def test_those_who_shoot_take_who_stands_behind_the_wall_where_no_tower_is_near() -> None:
    wave = _closed()
    wave.towers = set()
    wave.camp = (80, 60)
    assert _of(wave, wave.passes(4), ARCHER) == {VILLAGER}


def test_a_wave_that_marches_round_a_corner_and_dies_at_the_wall_breaches_within_two_orders() -> None:
    """Seen on 2026-12-31 (try 112): no blow fell. Their first man dies, another becomes first, the house and the
    tower inside are within 8 tiles of them, and the tower shoots.
    """
    places = [(78, 44), (76, 44), (79, 43), (75, 43), (77, 43), (74, 44), (80, 44), (75, 42)]
    wall = {(x, 45) for x in range(70, 91)}
    wave = Wave(men=_men(*[(x - 24, y) for x, y in places]), camp=(87, 60), walls=wall)
    wave.towers, wave.houses = {(78, 47)}, {(78, 50), (82, 50)}
    for step in (18, 12, 6):  # On the way.
        for man, (x, y) in zip(wave.men, places, strict=True):
            man.at = x - step, y
        assert WALL not in wave.passes().values()
    for man, at in zip(wave.men, places, strict=True):
        man.at = at
    _ = wave.passes(2)
    for _ in range(4):  # One dies between two orders, and the next is another kind of man.
        _ = wave.men.pop(0)
        told = wave.passes()
        assert _of(wave, told, INFANTRY) == {WALL}


def test_a_wave_that_walks_past_a_wall_leaves_it_alone() -> None:
    wave = _closed()
    for step in range(5):  # Away from where it goes, along the wall.
        for man in wave.men:
            man.at = 69 - step, 60 - 5 * step
        assert WALL not in wave.passes().values()
    assert not wave.auto_walls


def test_a_wave_that_walks_on_through_a_gap_leaves_the_wall_alone() -> None:
    wave = Wave(men=_men((60, 60), (59, 61)), camp=(90, 60), walls={(70, y) for y in range(50, 71) if y != 60})
    for x in (66, 70, 74, 80):
        for man in wave.men:
            man.at = x, 60
        assert WALL not in wave.passes().values()


def test_a_wave_that_has_come_to_its_target_inside_leaves_the_wall_behind_it_alone() -> None:
    wave = Wave(men=_men((73, 60), (73, 61)), walls={(70, y) for y in range(50, 71)}, houses={(74, 60)})
    assert WALL not in wave.passes(20).values()


@pytest.mark.parametrize("beside", [{"soldiers": {(69, 59)}}, {"villagers": {(68, 60)}}])
def test_a_wave_that_fights_someone_beside_a_wall_leaves_the_wall_alone(beside: dict[str, set[Spot]]) -> None:
    wave = _closed()
    wave.towers = set()
    for name, value in beside.items():
        setattr(wave, name, value)
    assert WALL not in wave.passes(20).values()


def test_once_the_piece_is_gone_the_wave_goes_on_and_takes_the_tower() -> None:
    wave = _closed()
    _ = wave.passes(4)
    wave.walls.discard((wave.goals["gl-breach-x"], wave.goals["gl-breach-x-y"]))
    for man in wave.men:
        man.at = 71, 60
    told = wave.passes(2)
    assert set(told.values()) == {TOWER}


def test_a_wave_that_sees_no_wall_gets_only_the_order_of_before() -> None:
    wave = Wave(men=_men((60, 60), (61, 60)), houses={(64, 60)})
    assert set(wave.passes(20).values()) == {HOUSE}
    assert not wave.auto_walls


def test_a_new_wave_knows_nothing_of_the_wall_that_the_last_one_broke() -> None:
    wave = _closed()
    _ = wave.passes(4)
    wave.walls.clear()
    _ = wave.passes(3)
    wave.towers = set()
    wave.new_wave()
    assert not wave.passes(5)
    assert not wave.auto_walls


def test_a_wave_before_a_wall_that_it_cannot_reach_goes_home_after_about_two_minutes() -> None:
    wave = _closed()
    _ = wave.passes(15)
    assert not wave.home
    _ = wave.passes(15)
    assert wave.home


def test_a_wave_that_is_bringing_a_piece_down_stays() -> None:
    wave = _closed()
    for left in range(60, 0, -1):
        wave.hitpoints = dict.fromkeys(wave.walls, left)
        _ = wave.passes()
    assert not wave.home
