"""Which achievements a save has. One that was met waits until the player accepts it, and from then on it stays."""

from collections.abc import Sequence
from dataclasses import replace

from crucible.achievements.book import Achievement, achievements
from crucible.achievements.conditions import met
from crucible.feats.book import BOOK
from crucible.melee.save import Save


def usable(one: Achievement, seen: frozenset[str] = BOOK.seen) -> bool:
    """Say whether every number that it asks for was shown in a match."""
    return seen.issuperset(one.needs)


def held(save: Save, every: Sequence[Achievement] | None = None) -> tuple[Achievement, ...]:
    """Give the achievements that the player has accepted, in the order of the data. They alone give their buff."""
    return tuple(one for one in (achievements() if every is None else every) if one.id in save.accepted)


def due(save: Save, seen: frozenset[str] = BOOK.seen) -> tuple[Achievement, ...]:
    """Give the achievements that were met and wait to be accepted."""
    return tuple(one for one in achievements() if one.id not in save.accepted and usable(one, seen) and met(one, save))


def accept(save: Save, name: str) -> Save:
    """Take the buff of an achievement that waits. Without one, the save stays as it is."""
    if name not in {one.id for one in due(save)}:
        return save
    return replace(save, accepted=(*save.accepted, name))
