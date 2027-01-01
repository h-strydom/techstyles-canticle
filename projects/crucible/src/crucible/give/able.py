"""Says whether a battle can give what a modifier promises."""

from collections.abc import Iterable

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.give.commands import ELSEWHERE, UndeliverableError, commands
from crucible.give.later import concrete

_ANY = "Britons"  # What is written in for your Castle unit differs, but not whether it can be given.


def why_not(catalogue: Catalogue, effects: Iterable[Effect]) -> str:
    """Say why these effects cannot be given, or nothing."""
    listed = tuple(effects)
    if not listed:
        return "it has no effect"
    try:
        for effect in concrete(catalogue, listed, _ANY, (), 0):
            if not commands(catalogue, effect) and effect.do not in ELSEWHERE:
                return f"{effect.do} reaches nothing"
    except (UndeliverableError, KeyError) as problem:
        return str(problem)
    return ""
