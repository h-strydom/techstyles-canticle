"""What we add to every mission for comfort, on top of the original. comfort.md says why.

comfort.json switches each item on or off. Its exceptions are missions that keep the original, each with the reason.
"""

import json
from dataclasses import dataclass, field, replace
from importlib.resources import files
from typing import TypedDict, cast

from ror_missions.originals import Original


class _Population(TypedDict):
    on: bool
    limit: int
    exceptions: dict[str, str]


class _Settings(TypedDict):
    population: _Population


@dataclass(frozen=True)
class Comfort:
    """What is switched on. `Comfort()` is the bare original."""

    population: int = 0
    keeps_population: dict[str, str] = field(default_factory=dict)

    def on_top_of(self, original: Original, mission: str) -> Original:
        """Return the mission with our comfort. Only the person gets a higher limit, so no opponent grows stronger."""
        if not self.population or mission in self.keeps_population:
            return original
        players = tuple(
            replace(player, population=max(player.population, self.population)) if player.plays else player
            for player in original.players
        )
        return replace(original, players=players)


def switched_on() -> Comfort:
    """Read what comfort.json switches on."""
    text = files("ror_missions").joinpath("comfort.json").read_text(encoding="utf-8")
    population = cast("_Settings", json.loads(text))["population"]
    return Comfort(population["limit"] if population["on"] else 0, population["exceptions"])
