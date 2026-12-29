"""The maps that there are."""

from crucible.maps.archetype import Archetype
from crucible.maps.dials import FOOD, MIDDLE, MINES, PONDS, PREY, START, WAYS

ARABIA = Archetype(
    "Arabia",
    (START, MINES, FOOD, PREY, PONDS),
    woodlines=3,
    forests=4,
    hills=3,
    extra_piles=1,
)
GOLDEN_PIT = Archetype(
    "Golden Pit",
    (MIDDLE, START, MINES, FOOD, PREY, PONDS),
    woodlines=3,
    forests=3,
    rim=True,
    pit=0.15,
)
BLACK_FOREST = Archetype(
    "Black Forest",
    (WAYS, START, MINES, FOOD, PREY, PONDS),
    closed=True,
)

ARCHETYPES = {"arabia": ARABIA, "golden-pit": GOLDEN_PIT, "black-forest": BLACK_FOREST}
