"""What lies about on a map is never taken for something to gather. Only a look in the game can tell."""

from crucible.field import DECORATION
from crucible.scenario_objects import OBJECTS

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
