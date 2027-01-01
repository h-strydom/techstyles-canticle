"""What the short test matches share: objects put near a town, and lines of the chat that repeat."""

from collections.abc import Sequence

from crucible.field import Field, Kind, Thing
from crucible.places import closed_to, closest_free
from scenarios.library import Scenario
from scenarios.rome import Spot, place


class Placer:
    """Puts objects on free tiles of a field, none on another."""

    def __init__(self, scenario: Scenario, field: Field) -> None:
        self.scenario: Scenario = scenario
        self.field: Field = field
        self.used: set[tuple[int, int]] = set()
        for player in field.players():
            self.used |= closed_to(field, field.start(player))

    def put(self, owner: int, unit: int, around: Thing, away: float, kind: Kind = Kind.VILLAGER) -> tuple[int, Thing]:
        """Put one object as near to `around` as it goes, at least `away` tiles from it. Give its number and place.

        `kind` says how much room it takes.
        """
        spot = closest_free(self.used, self.field.size, around, kind, away)
        self.used |= set(spot.tiles())
        height = self.field.heights[int(spot.y) * self.field.size + int(spot.x)] if self.field.heights else 0
        return place(self.scenario, owner, unit, Spot(spot.x, spot.y, height)), spot


def says(lines: Sequence[tuple[str, str]], name: str, every: int) -> str:
    """Give a rule that tells in the chat, every `every` seconds, what each line reads."""
    chat = "\n".join(f'    xsChatData("{words}: " + {read});' for words, read in lines)
    return f"rule {name}\n    active\n    minInterval {every}\n    maxInterval {every}\n{{\n{chat}\n}}\n"
