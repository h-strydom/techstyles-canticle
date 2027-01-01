"""No small plant stands on a cliff as one sees it, and no tree there that nobody can fell (4428)."""

from ror_missions.originals import Object, Original, Player
from ror_missions.undergrowth import left_bare

SHRUB, PALM, ROCK, CLIFF = 407, 152, 186, 264  # Kinds of the original.
FACE = 1  # A picture of a cliff that runs up the screen.
SIDE = 40
GRASS, WATER = 0, 1


def _thing(number: int, kind: int, x: float, y: float, picture: int = 0) -> Object:
    return Object(number, kind, x, y, 0, picture, 2)


def _mission(neutral: list[Object], terrain: bytes | None = None, heights: bytes | None = None) -> Original:
    person = Player(1, "Tribe", True, 1, "Stone Age", 0, 0, 0, 0, 50, (), (), (0,) * 8, (), (), False)
    flat = bytes(SIDE * SIDE)
    return Original(SIDE, SIDE, terrain or flat, heights or flat, {}, (person,), tuple(neutral))


def _gone(mission: Original) -> set[int]:
    return {mission.neutral[place].id for place in left_bare(mission, 0)}


def test_plants_on_a_cliff_go_and_those_above_and_below_stay() -> None:
    cliff = _thing(1, CLIFF, 20.5, 20.5, FACE)
    on_it = _thing(2, SHRUB, 20.5, 20.5)
    behind_its_top = _thing(3, SHRUB, 21.5, 17.5)  # Three tiles away, and still under the picture.
    above, below = _thing(4, SHRUB, 25.5, 15.5), _thing(5, SHRUB, 15.5, 25.5)
    assert _gone(_mission([cliff, on_it, behind_its_top, above, below])) == {2, 3}


def test_rocks_stay() -> None:
    mission = _mission([_thing(1, CLIFF, 20.5, 20.5, FACE), _thing(2, ROCK, 20.5, 20.5)])
    assert not _gone(mission)


def test_a_plant_on_higher_ground_is_drawn_further_up_the_screen() -> None:
    heights = bytearray(SIDE * SIDE)
    heights[22 * SIDE + 18] = 4
    cliff, plant = _thing(1, CLIFF, 20.5, 20.5, FACE), _thing(2, SHRUB, 18.5, 22.5)
    assert not _gone(_mission([cliff, plant]))
    assert _gone(_mission([cliff, plant], heights=bytes(heights))) == {2}


def test_a_tree_on_a_cliff_stays_where_a_villager_can_reach_it() -> None:
    cliff, tree = _thing(1, CLIFF, 20.5, 20.5, FACE), _thing(2, PALM, 21.5, 17.5)
    assert not _gone(_mission([cliff, tree]))
    shut = bytearray([WATER]) * (SIDE * SIDE)
    shut[17 * SIDE + 21] = GRASS
    assert _gone(_mission([cliff, tree], terrain=bytes(shut))) == {2}
