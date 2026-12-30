"""The one place that says which civilizations the player of a save has."""

from crucible.mixing.model import Mixing


def owned(mixing: Mixing) -> frozenset[str]:
    """Give the main civilization of the save, and those that were unlocked since."""
    return frozenset({mixing.civ, *mixing.unlocked})
