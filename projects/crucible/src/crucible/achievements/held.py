"""Which achievements a save has. Once met it stays, whatever later changes in the list."""

from collections.abc import Sequence
from dataclasses import replace

from crucible.achievements.book import Achievement, achievements
from crucible.achievements.conditions import met
from crucible.feats.book import BOOK
from crucible.melee.save import Save


def usable(one: Achievement, seen: frozenset[str] = BOOK.seen) -> bool:
    """Say whether every number that it asks for was shown in a match."""
    return seen.issuperset(one.needs)


def held(
    save: Save, seen: frozenset[str] = BOOK.seen, every: Sequence[Achievement] | None = None
) -> tuple[Achievement, ...]:
    """Give the achievements of a save, in the order of the data."""
    every = achievements() if every is None else every
    return tuple(one for one in every if one.id in save.achieved or (usable(one, seen) and met(one.id, save)))


def kept(save: Save) -> Save:
    """Write into the save what was met, after a result."""
    new = tuple(one.id for one in held(save) if one.id not in save.achieved)
    return replace(save, achieved=(*save.achieved, *new)) if new else save
