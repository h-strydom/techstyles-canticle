"""Which sites a map gets: the dial says what kind, and the map's own numbers say which, and for which group."""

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


def _ruins(rng: random.Random, count: int) -> list[int]:
    """Return ruins of different kinds. Only where there are too few kinds, one comes again for another group."""
    kinds: dict[str, list[int]] = {}
    for number, site in enumerate(SITES):
        if not site.monument:
            kinds.setdefault(site.kind or site.id, []).append(number)
    found = [rng.choice(kinds[kind]) for kind in rng.sample(list(kinds), min(count, len(kinds)))]
    others = [n for numbers in kinds.values() for n in numbers if len(numbers) > 1 and n not in found]
    return found + rng.sample(others, count - len(found))


def picked(rng: random.Random, asked: str, sides: int) -> list[int]:
    """Return the numbers of the sites: a monument of one resource, and ruins that are all different.

    Three or more sides get a ruin between each two neighbours, two sides one or two.
    """
    monuments = [number for number, site in enumerate(SITES) if site.monument]
    found = [rng.choice(monuments)] if asked in ("monument", "both") else []
    if asked in ("ruins", "both"):
        found += _ruins(rng, sides if sides > TWO_SIDES else rng.randint(1, TWO_SIDES))
    return found
