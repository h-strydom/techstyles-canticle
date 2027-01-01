"""What lies about on a map: never taken for something to gather, and not all alike."""

from crucible.field import DECORATION, Kind
from crucible.scenario_objects import LOOKS, MIXED, OBJECTS, look

LOOKS_LIKE_A_RESOURCE = {
    334: "Flowers 1 is a carpet of low green plants with red dots, several tiles wide, like forage bushes",
}


def test_no_decoration_looks_like_a_resource() -> None:
    found = {
        OBJECTS[kind]: LOOKS_LIKE_A_RESOURCE[OBJECTS[kind]]
        for kind in DECORATION
        if OBJECTS[kind] in LOOKS_LIKE_A_RESOURCE
    }
    assert not found


def test_the_trees_of_a_forest_show_all_the_pictures_that_the_game_has() -> None:
    oak = OBJECTS[Kind.TREE]
    forest = [look(oak, x + 0.5, y + 0.5) for x in range(60) for y in range(60)]
    assert {const for const, _ in forest} == set(MIXED[oak])
    assert {frame for const, frame in forest if const == oak} == set(range(LOOKS[oak]))
    assert look(oak, 7.5, 9.5) == look(oak, 7.5, 9.5)
