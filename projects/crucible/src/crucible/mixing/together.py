"""Two pieces that change the same number add up. A preview says so."""

from crucible.civs.ladder import Key
from crucible.mixing.places import Place
from crucible.mixing.stock import Stock

# Verbs that change a number by an amount or a factor, whichever way they say it.
_CHANGES = ("times", "add", "faster")


def _meet(one: Key, other: Key) -> bool:
    """Say whether two keys of `strengths` are one number. No resource named means all of them."""
    head, other_head = one[:-4], other[:-4]
    resource, other_resource = one[-4], other[-4]
    return (
        one[-3:] == other[-3:]
        and len(head) == len(other_head)
        and all(a == b or (a in _CHANGES and b in _CHANGES) for a, b in zip(head, other_head, strict=True))
        and (resource == other_resource or not resource or not other_resource)
    )


def notes(stock: Stock, places: tuple[Place, ...], new: Place) -> tuple[str, ...]:
    """Name the standing pieces that a new one adds up with."""
    mine = stock.strengths(new.piece.versions[new.version])
    found: list[str] = []
    for place in places:
        theirs = stock.strengths(place.piece.versions[place.version])
        if any(_meet(one, other) for one in mine for other in theirs):
            found.append(f"It adds up with {place.piece.key}.")
    return tuple(found)
