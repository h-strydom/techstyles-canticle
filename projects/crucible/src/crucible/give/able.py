"""Says whether a battle can give what a modifier promises."""

from collections.abc import Iterable

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.give.commands import ON_THE_MAP, UndeliverableError, commands


def why_not(catalogue: Catalogue, effects: Iterable[Effect]) -> str:
    """Say why these effects cannot be given, or nothing."""
    listed = tuple(effects)
    if not listed:
        return "it has no effect"
    try:
        for effect in listed:
            if not commands(catalogue, effect) and effect.do not in ON_THE_MAP:
                return f"{effect.do} reaches nothing"
    except (UndeliverableError, KeyError) as problem:
        return str(problem)
    return ""
