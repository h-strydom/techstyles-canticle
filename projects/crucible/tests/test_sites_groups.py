"""The ruins for range and for hit points: each rolls the group that it is for."""

import random

from crucible.sites.data import SITES
from crucible.sites.pick import picked


def test_range_and_health_roll_a_group_and_no_two_sites_are_the_same() -> None:
    rolled = set[str]()
    for seed in range(200):
        for sides in (2, 8):
            found = picked(random.Random(seed), "both", sides)
            assert len(set(found)) == len(found)
            rolled |= {SITES[number].id for number in found}
            assert picked(random.Random(seed), "both", sides) == found
    assert rolled == {site.id for site in SITES}
