"""What a map cannot hold is not offered for it.

A monument needs a middle that is about as far for every side. Ruins need neighbours of two sides to be about equally
far from a free spot. Eight who stand alone leave no room for walls beside a band.
"""

from collections import Counter
from collections.abc import Sequence

from crucible.maps.archetypes import ALL
from crucible.maps.dials import Dials

TWO_SIDES = 2
CROWDED = 4  # of one team, from which the rich Pit has no spot for ruins that is as far for both sides
ALONE = 8  # players who each have a slice of their own
# What the dial for sites becomes where there is no place for a monument.
WITHOUT = {"monument": "none", "both": "ruins"}
# And where there is no place for ruins: behind a band with one passage, neighbours are not equally far from any.
WITHOUT_RUINS = {"ruins": "none", "both": "monument"}


def _middle_is_open(kind: str, dials: Dials) -> bool:
    archetype = ALL[kind]
    # A band runs through the middle, a closed map is forest there, and a mountain or a wood fills it.
    band = archetype.feature == "band" and dials.get("band") != "everything"
    blocked = band or archetype.closed or dials.get("centre") in ("mountain", "wood")
    return not blocked


def _room_for_ruins(kind: str, dials: Dials, teams: Sequence[int]) -> bool:
    # Behind a band with one passage, neighbours are not equally far from any spot.
    if ALL[kind].feature == "band" and dials.get("passages") == "1":
        return False
    sizes = Counter(teams).values()
    return not (dials.get("centre") == "everything" and len(sizes) == TWO_SIDES and max(sizes) >= CROWDED)


def fitted(kind: str, dials: Dials, teams: Sequence[int]) -> dict[str, str]:
    """Return the dials with nothing that this map cannot hold for these teams.

    Between two sides there is always a fair place for a monument beside the middle. A roll has to take its dials
    through here.
    """
    found = dict(dials)
    asked = found.get("sites", "none")
    if len(set(teams)) > TWO_SIDES and asked in WITHOUT and not _middle_is_open(kind, found):
        found["sites"] = WITHOUT[asked]
    asked = found.get("sites", "none")
    if asked in WITHOUT_RUINS and not _room_for_ruins(kind, found, teams):
        found["sites"] = WITHOUT_RUINS[asked]
    if len(set(teams)) == ALONE and found.get("band") in ("cliffs", "everything") and "start" in found:
        found["start"] = "open"
    return found
