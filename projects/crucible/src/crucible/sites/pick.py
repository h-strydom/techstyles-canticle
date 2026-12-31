"""Which sites a map gets: the dial says what kind, and the map's own numbers say which."""

import random

from crucible.maps.dials import Dial
from crucible.sites.data import SITES

SITE_DIAL = Dial(
    "sites",
    {"none": "", "monument": "Monument", "ruins": "Ruins", "both": "Monument and ruins"},
    "none",
    (6, 1, 1, 1),
)
TWO_SIDES = 2


def picked(rng: random.Random, asked: str, sides: int) -> list[int]:
    """Return the numbers of the sites: a monument of one resource, and ruins that are all different.

    Three or more sides get a ruin between each two neighbours, two sides one or two.
    """
    monuments = [number for number, site in enumerate(SITES) if site.monument]
    ruins = [number for number, site in enumerate(SITES) if not site.monument]
    found = [rng.choice(monuments)] if asked in ("monument", "both") else []
    if asked in ("ruins", "both"):
        count = sides if sides > TWO_SIDES else rng.randint(1, TWO_SIDES)
        found += rng.sample(ruins, count)
    return found
