"""A button that hides another is a fault: a player gets no two units on one button of one building."""

from collections.abc import Iterable

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.give import elite
from crucible.give.commands import UndeliverableError


def clash(catalogue: Catalogue, effects: Iterable[Effect]) -> str:
    """Look over all that one player is let train. Say which two of the units would share a button, or nothing."""
    taken: dict[tuple[int, int], str] = {}
    for effect in effects:
        if effect.do != "train":
            continue
        if found := catalogue.elite_of(effect.on) or catalogue.trained_of(effect.on):
            other = taken.setdefault((found.at, elite.button(found.at)), effect.on[0])
            if other != effect.on[0]:
                return f"the {other} and the {effect.on[0]} would stand on one button, and one would hide the other"
    return ""


def refuse_clashes(catalogue: Catalogue, effects: Iterable[Effect]) -> None:
    """Refuse what would put two units on one button.

    Raises:
        UndeliverableError: two of these units would stand on the same button.
    """
    if said := clash(catalogue, effects):
        raise UndeliverableError(said)
