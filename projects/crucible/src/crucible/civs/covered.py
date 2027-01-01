"""Says whether another effect of a piece already gives a command of the game's data that a borrowed effect drops."""

from collections.abc import Iterable

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.civs.unsaid import spoken
from techtree.tree import Command, Tree

_ATTRIBUTE, _RESOURCE, _SPAWN = (0, 4, 5), (1, 6), 7
_SEARCH_RADIUS, _RANGE = 23, 12  # How far a unit looks for work goes with how far it reaches.


def covered(
    tree: Tree, catalogue: Catalogue, others: Iterable[Effect], command: Command, playable: frozenset[int]
) -> bool:
    """Whether what the command changes is said by one of the other effects."""
    effects = tuple(others)
    if command.kind == _SPAWN:
        return any(each.do == "comes_free" for each in effects)
    said = spoken(catalogue, tree, effects)
    if command.kind in _RESOURCE:
        return command.a in said.resources
    if command.kind not in _ATTRIBUTE:
        return False
    reached = [command.a] if command.a >= 0 else _class(tree, command.b, playable)
    attribute = _RANGE if command.c == _SEARCH_RADIUS else command.c
    return bool(reached) and all((number, attribute) in said.things for number in reached)


def _class(tree: Tree, kind: int, playable: frozenset[int]) -> list[int]:
    return [n for n, thing in tree.things.items() if thing.kind == kind and n in playable and thing.places]
