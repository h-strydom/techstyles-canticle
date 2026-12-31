"""The trigger variables of a battle: no two features of the script use the same one, all of them at once."""

import random
import re
from itertools import chain

from crucible import king, scenario_relic
from crucible.sites import script
from crucible.sites.pick import picked

PLAYERS = 8
MOST = 256  # the game has the variables 0 to 255


def of_sites(sites: list[int]) -> set[int]:
    """Give the variables that the script of these sites uses."""
    text = script.script(sites, PLAYERS, (0.5,) * PLAYERS)
    given = re.findall(r"(?m)^\s+crucible(?:Give|Take)(?:Share|Cut)\d*\(\d+, (\d+), (?:before|after)\);", text)
    held = range(script.FIRST_VARIABLE, script.FIRST_GIVEN)  # who holds, what was given, and who is gone
    return {*held, *map(int, given)}


def test_no_two_features_share_a_variable() -> None:
    features = {
        "defeats": set(range(PLAYERS)),
        "kings": set(range(king.VARIABLE, king.VARIABLE + PLAYERS)),
        "relic": {scenario_relic.GIVEN},
    }
    fixed = set(chain.from_iterable(features.values()))
    assert len(fixed) == sum(map(len, features.values()))
    for seed in range(40):  # the maps with the most sites: all sides of 8, with a monument and ruins
        sites = picked(random.Random(seed), "both", PLAYERS)
        used = of_sites(sites)
        assert not used & fixed, (sites, sorted(used & fixed))
        assert max(used) < MOST, sites
