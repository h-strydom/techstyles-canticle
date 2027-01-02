"""The maps that there are."""

from crucible.maps.archetype import Archetype
from crucible.maps.biomes import BIOME
from crucible.maps.dials import FOOD, MIDDLE, MINES, PONDS, PREY, RELICS, START, WAYS
from crucible.maps.land import levels
from crucible.maps.land.holdings import DEFENCE, DEVELOPED
from crucible.sites.pick import SITE_DIAL

HOLDINGS = (DEFENCE, DEVELOPED, SITE_DIAL)
ARABIA = Archetype(
    "Arabia",
    (START, MINES, FOOD, PREY, PONDS, RELICS),
    woodlines=3,
    forests=4,
    hills=3,
    extra_piles=1,
)
GOLDEN_PIT = Archetype(
    "Golden Pit",
    (MIDDLE, START, MINES, FOOD, PREY, PONDS, RELICS),
    woodlines=3,
    forests=3,
    rim=True,
    pit=0.15,
)
BLACK_FOREST = Archetype(
    "Black Forest",
    (WAYS, START, MINES, FOOD, PREY, PONDS, RELICS),
    closed=True,
)

ARCHETYPES = {"arabia": ARABIA, "golden-pit": GOLDEN_PIT, "black-forest": BLACK_FOREST}

# The maps with levels. A roll takes none of them until a match showed it, so they stand apart from those above,
# whose maps follow from the seeds that saves hold.
LAND = {
    "arabia-2": Archetype("Arabia", (levels.WALLS, *levels.ALL, PONDS, *HOLDINGS, BIOME), hills=3, levels=True),
    "divide": Archetype(
        "Divide",
        (levels.BAND, levels.PASSAGES, levels.WALLS, *levels.ALL, PONDS, *HOLDINGS, BIOME),
        hills=3,
        levels=True,
        feature="band",
    ),
    "pit": Archetype(
        "Pit",
        (levels.CENTRE, levels.WALLS, *levels.ALL, PONDS, *HOLDINGS, BIOME),
        hills=3,
        pit=0.15,
        levels=True,
        feature="centre",
    ),
    # Forest is all around, so its wood has no level.
    "black-forest-2": Archetype(
        "Black Forest",
        (WAYS, levels.WALLS, levels.FOOD, levels.GOLD, levels.STONE, RELICS, PONDS, *HOLDINGS, BIOME),
        closed=True,
        levels=True,
    ),
}
ALL = {**ARCHETYPES, **LAND}
