"""A wave before a closed wall breaks it: the user, 2026-12-30: "destroy the walls then the towers ... Archers should
focus the towers or units behind the walls. If they can path through to get to the towers they should" (#4335).

The rules of a script run here on a model of one wave (breach_model.py).
"""

import pytest
from breach_model import ARCHER, FOE, HOUSE, INFANTRY, TOWER, VILLAGER, WALL, Man, Spot, Wave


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


def _hits(wave: Wave, target: Spot, passes: int) -> set[int]:
    """Give what the men were told while the target loses hit points."""
    told: set[int] = set()
    for left in range(passes, 0, -1):
        wave.hitpoints = {target: left}
        told |= set(wave.passes().values())
    return told


def _line(x: int, *, gap: tuple[int, ...] = ()) -> set[Spot]:
    return {(x, y) for y in range(50, 71) if y not in gap}


@pytest.mark.parametrize("strikes", [True, False])
@pytest.mark.parametrize(
    ("man", "target", "walls", "tower"),
    [
        ((69, 60), (70, 60), _line(70, gap=(64, 65, 66)) - {(70, 60)}, True),  # A tower in a line with a gap.
        ((68, 60), (70, 60), {(72, y) for y in range(58, 63)}, False),  # Five pieces behind a House.
        ((72, 60), (71, 60), _line(70), False),  # Inside already, a House along the inner side.
    ],
)
def test_a_wave_that_hits_a_target_with_the_way_open_stays_on_it(
    man: Spot, target: Spot, walls: set[Spot], tower: bool, strikes: bool
) -> None:
    wave = Wave(men=_men(man, man), walls=walls)
    wave.towers, wave.houses = ({target}, set()) if tower else (set(), {target})
    told = _hits(wave, target, 12) if strikes else set(wave.passes(12).values())
    assert WALL not in told


def test_a_man_who_strikes_a_house_with_a_piece_right_beside_him_is_not_blocked() -> None:
    wave = Wave(men=_men((71, 60)), walls=_line(70), houses={(73, 60)})
    assert WALL not in _hits(wave, (73, 60), 12)


@pytest.mark.parametrize("who", ["soldiers", "archers", "slingers"])
def test_men_answer_a_soldier_beside_them_and_go_back_to_the_wall(who: str) -> None:
    wave = _closed()
    _ = wave.passes(4)
    setattr(wave, who, {(65, 60)})  # On their side of the wall.
    for _ in range(3):
        assert _of(wave, wave.passes(), INFANTRY) == {FOE}
    setattr(wave, who, set())
    assert _of(wave, wave.passes(), INFANTRY) == {WALL}


@pytest.mark.parametrize("who", ["soldiers", "archers", "slingers"])
@pytest.mark.parametrize("behind", [(72, 61), (71, 60)])
def test_a_soldier_behind_the_closed_wall_whom_they_cannot_reach_leaves_them_at_it(who: str, behind: Spot) -> None:
    wave = _closed()
    setattr(wave, who, {behind})
    for _ in range(5):
        _ = wave.passes()
    assert _of(wave, wave.passes(), INFANTRY) == {WALL}


def test_archers_who_stand_to_shoot_over_a_wall_do_not_turn_those_still_on_their_way() -> None:
    wave = Wave(men=[Man(INFANTRY, (40, 60)), Man(ARCHER, (68, 60))], walls={(x, 57) for x in range(60, 80)})
    wave.houses = {(72, 56)}
    for step in range(6):
        wave.men[0].at = 40 + 5 * step, 60  # A man on the march comes this far between two orders.
        assert WALL not in wave.passes().values()


def test_a_wave_that_dies_at_the_wall_leaves_no_walls_to_be_taken_by_themselves() -> None:
    wave = _closed()
    _ = wave.passes(4)
    assert wave.auto_walls
    wave.men = []
    _ = wave.passes()
    assert not wave.auto_walls


def test_a_wave_goes_on_at_the_piece_that_is_damaged_if_it_lies_in_its_way() -> None:
    wave = _closed()
    wave.hitpoints = {(70, 62): 50, (70, 65): 10}  # The second one is hurt more, and is beside the way.
    _ = wave.passes(4)
    assert (wave.goals["gl-breach-x"], wave.goals["gl-breach-x-y"]) == (70, 62)


def test_the_order_that_comes_after_these_rules_reaches_who_shoots_too() -> None:
    """march.per orders whoever its search holds: the wave has to be in it, or the archers of a wave get no goal."""
    wave = Wave(men=_men((60, 60), (61, 60)), houses={(64, 60)})
    _ = wave.passes()
    assert sorted(man.kind for man in wave.local) == sorted(man.kind for man in wave.men)


def test_a_wave_that_stops_for_a_moment_beside_a_gap_at_its_tower_goes_in_without_a_blow_at_the_wall() -> None:
    """Seen on 2026-12-31: the gap two tiles away, the tower in the line of the wall was the target (#4418)."""
    wave = Wave(men=_men((71, 44), (70, 43)), walls={(x, 45) for x in (70, 71, 72, 77, 78)}, towers={(73, 45)})
    assert WALL not in wave.passes(2).values()


def _through() -> Wave:
    """Give a wave that has broken its piece."""
    wave = _closed()
    _ = wave.passes(4)
    wave.walls.discard((wave.goals["gl-breach-x"], wave.goals["gl-breach-x-y"]))
    _ = wave.passes()
    return wave


def test_a_wave_with_a_way_open_breaks_no_second_piece_beside_it() -> None:
    wave = _through()
    for man, at in zip(wave.men, ((69, 65), (68, 66)), strict=True):  # Somebody stands at the wall, 5 tiles off.
        man.at = at
    for _ in range(6):
        assert WALL not in wave.passes().values()


def test_a_wave_that_is_through_still_breaks_a_wall_that_stands_farther_in() -> None:
    wave = _through()
    wave.walls |= {(76, y) for y in range(50, 71)}
    wave.towers = {(80, 60)}
    for man, at in zip(wave.men, ((75, 60), (74, 61)), strict=True):
        man.at = at
    assert _of(wave, wave.passes(4), INFANTRY) == {WALL}
