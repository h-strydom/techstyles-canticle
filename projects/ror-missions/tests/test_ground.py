"""Small spots of road take the ground around them, and roads stay."""

from collections import Counter

from ror_missions.conversion import new_terrain
from ror_missions.ground import without_spots_of_road
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name

GRASS, WATER, SAND, OAKS, GRAVEL, STONE, SAND_ROAD = 0, 1, 6, 10, 29, 32, 33


def _map(*rows: str) -> bytes:
    kinds = {".": GRASS, "w": WATER, "s": SAND, "o": OAKS, "g": GRAVEL, "#": STONE, "=": SAND_ROAD}
    return bytes(kinds[each] for row in rows for each in row)


def test_a_small_spot_takes_the_ground_around_it() -> None:
    before = _map("ssss....", "s#ss....", "ssss..#.", "......##", "........", "........", "........", "........")
    after = _map("ssss....", "ssss....", "ssss....", "........", "........", "........", "........", "........")
    assert without_spots_of_road(before, 8) == after


def test_a_road_stays_also_where_it_only_touches_at_corners() -> None:
    road = _map("#.......", ".#......", "..#.....", "...#....", "....#...", ".....#..", "......#.", ".......#")
    assert without_spots_of_road(road, 8) == road


def test_a_spot_never_becomes_forest_or_water() -> None:
    before = _map("oooo", "o#oo", "wwww", "...w")
    assert without_spots_of_road(before, 4) == _map("oooo", "o.oo", "wwww", "...w")


def test_a_worn_road_keeps_no_hole() -> None:
    before = _map("..gg....", "..gg....", "..##....", "..##....", "..##....", "..gg....", "..gg....", "........")
    after = _map(*["..gg...."] * 7, "........")
    assert without_spots_of_road(before, 8) == after


def test_paving_in_a_road_of_sand_becomes_sand_road() -> None:
    before = _map("........", "===#====", "........", "........", "........", "........", "........", "........")
    after = _map("........", "========", "........", "........", "........", "........", "........", "........")
    assert without_spots_of_road(before, 8) == after


def test_no_small_spot_of_road_is_left_in_any_mission() -> None:
    for mission in all_missions(KEPT):
        original = load(mission)
        once = without_spots_of_road(original.terrain, original.width)
        assert without_spots_of_road(once, original.width) == once
        changed = Counter(old for old, new in zip(original.terrain, once, strict=True) if old != new)
        assert set(changed) <= {STONE}


def test_the_owner_sees_no_paving_where_the_original_has_pale_patches() -> None:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == "ascent-of-egypt-4")
    original = load(mission)
    assert sum(kind == STONE for kind in original.terrain) == 26
    scenario, _ = laid_out(original)
    assert new_terrain(STONE) not in {tile.terrain_id for tile in scenario.map_manager.terrain}
