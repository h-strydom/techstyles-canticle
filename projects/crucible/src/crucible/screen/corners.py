"""The picture of a dial, or of one of its values, where `data/map_signs.json` names none."""

from collections.abc import Mapping

# An open start is the plain case, and has none.
PICTURES: Mapping[str, str] = {
    "start=palisade": "palisade",
    "start=stone": "walls",
    "ways": "gate",
    "mines": "resources",
    "food": "resources",
    "prey": "resources",
    "middle=gold": "gold",
    "middle=wood": "wood",
    "middle=hunt": "meat",
    "ponds": "ponds",
    "band=cliffs": "hills",
    "band=everything": "passes",
    "centre=everything": "treasure",
}
