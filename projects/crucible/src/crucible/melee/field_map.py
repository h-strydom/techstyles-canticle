"""The map of a rolled battle. It follows from the seed, so a battle that is brought back has its old map."""

import random

from crucible.maps.archetypes import ARCHETYPES
from crucible.maps.dials import rolled as rolled_dials
from crucible.maps.fitted import fitted
from crucible.maps.make import Spec
from crucible.melee.model import Rolled, Side


def _teams(found: Rolled) -> tuple[int, ...]:
    """Give the team of each player: you, then your ally, then the enemies."""
    ally = (1,) if found.ally else ()
    apart = found.side is Side.APART
    return (1, *ally, *(2 + place if apart else 2 for place in range(len(found.enemies))))


def spec(found: Rolled) -> Spec:
    """Say which map this battle is played on."""
    rng = random.Random(f"{found.seed}:map")
    archetype = rng.choice(list(ARCHETYPES))
    dials = rolled_dials(ARCHETYPES[archetype].dials, rng)
    dials |= {name: value for name, value in found.dials if name in dials}
    teams = _teams(found)
    return Spec(found.seed, archetype, teams, fitted(archetype, dials, len(set(teams))))
