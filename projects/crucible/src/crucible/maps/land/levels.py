"""The dials of the maps with levels, and what a feature does to them.

A feature that holds a resource (a band of gold, a wooded pit) makes that one resource very low at the starts and
holds most of it itself. Very low is never rolled. The owner decided this on 2026-12-31.
"""

from crucible.maps.dials import Dial, Dials

VERY_LOW, NORMAL = "very low", "normal"
# A feature that holds all four. The rolled levels then say how much lies in it, so a card says them.
EVERYTHING = "everything"


def _level(name: str, thing: str) -> Dial:
    words = {"low": f"Low {thing}", NORMAL: "", "high": f"High {thing}"}
    return Dial(name, words, NORMAL, (1, 3, 1))


WOOD = _level("wood", "wood")
FOOD = _level("food", "food")
GOLD = _level("gold", "gold")
STONE = _level("stone", "stone")
RELICS = _level("relics", "Relics")
ALL = (WOOD, FOOD, GOLD, STONE, RELICS)

WALLS = Dial(
    "start",
    {"open": "Open start", "palisade": "Palisade walls", "fortified": "Fortified palisade", "stone": "Stone walls"},
    "open",
    (6, 2, 1, 2),
)
BAND = Dial(
    "band",
    {
        "forest": "Forest divide",
        "gold": "Gold divide",
        "stone": "Stone divide",
        "cliffs": "Hills",
        "everything": "Passes",
    },
    "forest",
)
PASSAGES = Dial("passages", {"1": "One passage", "2": "Two passages", "3": "Three passages"}, "2")
CENTRE = Dial(
    "centre",
    {"gold": "Gold pit", "stone": "Stone pit", "wood": "Wooded pit", "animals": "Game pit", "mountain": "Mountain"}
    | {"everything": "Treasure pit"},
    "gold",
)

# The resource that each value of a feature holds. Cliffs and a mountain hold none.
HOLDS = {"gold": "gold", "stone": "stone", "forest": "wood", "wood": "wood", "animals": "food"}


def feature_of(dials: Dials) -> str:
    """Return the resource that the feature of a map holds, or nothing."""
    return HOLDS.get(dials.get("band", dials.get("centre", "")), "")


def said(dials: Dials) -> dict[str, str]:
    """Return the dials as a card says them: a rolled level of what the feature holds does not count."""
    held = feature_of(dials)
    return {name: NORMAL if name == held else value for name, value in dials.items()}


def levels(dials: Dials) -> dict[str, str]:
    """Return the level of each resource at the starts and the outskirts."""
    found = {name: dials.get(name, NORMAL) for name in ("wood", "food", "gold", "stone")}
    held = feature_of(dials)
    if held:
        found[held] = VERY_LOW
    if EVERYTHING in (dials.get("band"), dials.get("centre")):
        found = dict.fromkeys(found, VERY_LOW)
    return found
