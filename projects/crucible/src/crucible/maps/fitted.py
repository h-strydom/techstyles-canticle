"""What a map cannot hold is not offered for it: a monument needs a middle that is about as far for every side."""

from crucible.maps.archetypes import ALL
from crucible.maps.dials import Dials

TWO_SIDES = 2
# What the dial for sites becomes where there is no place for a monument.
WITHOUT = {"monument": "none", "both": "ruins"}


def _middle_is_open(kind: str, dials: Dials) -> bool:
    archetype = ALL[kind]
    # A band runs through the middle, a closed map is forest there, and a mountain or a wood fills it.
    blocked = archetype.feature == "band" or archetype.closed or dials.get("centre") in ("mountain", "wood")
    return not blocked


def fitted(kind: str, dials: Dials, sides: int) -> dict[str, str]:
    """Return the dials with nothing that this map cannot hold for so many sides.

    Between two sides there is always a fair place beside the middle. A roll has to take its dials through here.
    """
    found = dict(dials)
    asked = found.get("sites", "none")
    if sides > TWO_SIDES and asked in WITHOUT and not _middle_is_open(kind, found):
        found["sites"] = WITHOUT[asked]
    return found
