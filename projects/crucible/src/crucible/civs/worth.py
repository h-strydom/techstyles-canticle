"""A check that no building brings more than it costs: it would pay for the next one, and that has no end."""

from crucible.civs.load import Catalogue
from crucible.civs.model import VERSIONS, Effect

# What the game asks for each building that a piece names, all resources together.
COSTS = {
    "House": 25,
    "Mule Cart": 100,
    "Mill": 100,
    "Folwark": 100,
    "Lumber Camp": 100,
    "Mining Camp": 100,
    "Settlement": 125,
    "Dock": 150,
    "Harbor": 150,
    "Archery Range": 175,
    "Barracks": 175,
    "Stable": 175,
    "Siege Workshop": 200,
    "Town Center": 375,
}


def _brought(catalogue: Catalogue, effects: tuple[Effect, ...]) -> dict[str, float]:
    """Give what each building brings, all resources together."""
    found: dict[str, float] = {}
    for effect in effects:
        if effect.do != "build_bonus":
            continue
        for name in effect.on:
            for building in catalogue.groups[name[1:]].things if name.startswith("@") else (name,):
                found[building] = found.get(building, 0) + (effect.value or 0)
    return found


def overpaid(catalogue: Catalogue) -> list[str]:
    """List every building that brings more than it costs. Normal is as in the game, so it is left as it is."""
    return [
        f"{piece.key} {version}: {building} costs {COSTS[building]} and brings {brought:g}"
        for piece in catalogue.pieces.values()
        for version in VERSIONS[1:]
        if version in piece.versions
        for building, brought in _brought(catalogue, piece.versions[version]).items()
        if brought > COSTS[building]
    ]
