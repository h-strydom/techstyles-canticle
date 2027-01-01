"""What the targets of an effect are. A word that fits a building or a gatherer is chosen by these, not by a name."""

from functools import cached_property
from typing import final

from crucible.civs.model import Effect, Group

# Buildings that none of our groups of buildings holds.
_SINGLE = ("Town Center", "House", "Blacksmith", "University", "Market")
_GROUPS = ("all_buildings", "walls", "towers", "castles", "docks", "drop_sites", "monasteries", "military_buildings")
_RESEARCH = ("Blacksmith", "University", "Market", "Monastery", "Fortified Church")
_TRAIN = ("Barracks", "Stable", "Archery Range", "Siege Workshop", "Castle", "Krepost", "Town Center", "Dock", "Harbor")
BUILDERS = "Builder"
REPAIRERS = "Repairer"


@final
class Targets:
    """The things that one effect changes, with our lists written out."""

    def __init__(self, kinds: "Kinds", names: frozenset[str]) -> None:
        self._kinds = kinds
        self.names = names

    def _all_of(self, kind: frozenset[str]) -> bool:
        # A list by a rule, such as every unit, has no names here and is of no kind.
        return bool(self.names) and self.names <= kind

    @property
    def buildings(self) -> bool:
        return self._all_of(self._kinds.buildings)

    @property
    def walled(self) -> bool:
        """They shoot from inside walls, so their projectiles are arrows."""
        return bool(self.names & self._kinds.walled)

    @property
    def healers(self) -> bool:
        return self._all_of(self._kinds.healers)

    @property
    def traders(self) -> bool:
        return self._all_of(self._kinds.traders)

    @property
    def researchers(self) -> bool:
        return self._all_of(frozenset(_RESEARCH))

    @property
    def trainers(self) -> bool:
        return self._all_of(frozenset(_TRAIN))

    @property
    def gatherers(self) -> bool:
        return bool(self.names & self._kinds.gatherers)


@final
class Kinds:
    def __init__(self, groups: dict[str, Group]) -> None:
        self._groups = groups

    def of(self, effect: Effect) -> Targets:
        return Targets(self, self._spread(effect.on) - self._spread(effect.but))

    def _spread(self, names: tuple[str, ...]) -> frozenset[str]:
        found: set[str] = set()
        for name in names:
            found |= set(self._groups[name[1:]].things) if name.startswith("@") else {name}
        return frozenset(found - {""})

    def _things(self, *groups: str) -> frozenset[str]:
        return self._spread(tuple(f"@{each}" for each in groups if each in self._groups))

    @cached_property
    def buildings(self) -> frozenset[str]:
        return self._things(*_GROUPS) | frozenset(_SINGLE) | frozenset(_TRAIN)

    @cached_property
    def walled(self) -> frozenset[str]:
        return self._things("castles", "towers") | {"Castle", "Town Center"}

    @cached_property
    def healers(self) -> frozenset[str]:
        return self._things("monks") | {"Monk", "Warrior Priest"}

    @cached_property
    def traders(self) -> frozenset[str]:
        return self._things("trade_units") | {"Trade Cart", "Trade Cog"}

    @cached_property
    def gatherers(self) -> frozenset[str]:
        workers = self._things("all_economy", "farmers", "fishermen", "foragers", "hunters", "shepherds", "miners")
        return (workers | {"Farm"}) - self.traders - {BUILDERS, REPAIRERS}
