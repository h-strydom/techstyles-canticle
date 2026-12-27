"""Picks a wave of several kinds of soldiers, about as they stand at home.

A wave that only took the first so many of its search held the kinds that are searched first, and the others never left
while enough of those were there. So the script counts each kind, gives each one place, shares the other places out
after how many stand at home, and then cuts the list after each kind. Siege weapons and Scouts come first, as their own
settings have it.
"""

from collections.abc import Sequence
from dataclasses import dataclass

# The goals of this part. A search writes four numbers in a row.
FOUND, KINDS, TOTAL, REST, SPREAD, SEEN, EXTRA, ONE, PREFIX = 140, 144, 145, 146, 147, 148, 149, 150, 151
HAVE, UPTO = 152, 160  # One number for each kind from here on.
ALL = 240  # As many as a search of our own things can hold.


@dataclass(frozen=True)
class Picking:
    """The parts of a pick that the wave decides."""

    near: Sequence[str]  # What a search needs so that it only finds who is near enough.
    first: Sequence[str]  # The searches for those who leave before all kinds.
    stays: Sequence[str]  # What takes out of a search who does not leave.
    kinds: Sequence[str]


def goals(kinds: Sequence[str]) -> dict[str, int]:
    """Name the goals of a mixed wave."""
    named = {
        "gl-mix-found": FOUND,
        **{"gl-mix-kinds": KINDS, "gl-mix-total": TOTAL, "gl-mix-rest": REST, "gl-mix-spread": SPREAD},
        **{"gl-mix-seen": SEEN, "gl-mix-extra": EXTRA, "gl-mix-one": ONE, "gl-mix-first": PREFIX},
    }
    for place in range(1, len(kinds) + 1):
        named |= {f"gl-have-{place}": HAVE + place - 1, f"gl-upto-{place}": UPTO + place - 1}
    return named


def _search(picking: Picking, finds: Sequence[str]) -> list[str]:
    return [*picking.near, *finds, *picking.stays]


def _counted(picking: Picking) -> list[str]:
    """Count who stands at home: those who leave first, and each kind."""
    actions = [
        "up-full-reset-search",
        *_search(picking, picking.first),
        "up-get-search-state gl-mix-found",
        "up-modify-goal gl-mix-first g:= gl-mix-found",
        "up-modify-goal gl-mix-first g:min gl-wave-size",
    ]
    for place, kind in enumerate(picking.kinds, start=1):
        actions += [
            "up-full-reset-search",
            *_search(picking, [f"up-find-local c: {kind} c: {ALL}"]),
            "up-get-search-state gl-mix-found",
            f"up-modify-goal gl-have-{place} g:= gl-mix-found",
        ]
    return actions


def _shared(kinds: Sequence[str]) -> list[str]:
    """Say after each kind how long the list may be. Division may round: the last kind ends at the size all the same."""
    places = range(1, len(kinds) + 1)
    actions = ["set-goal gl-mix-kinds 0", "set-goal gl-mix-total 0"]
    for place in places:
        actions += [
            f"up-modify-goal gl-mix-one g:= gl-have-{place}",
            "up-modify-goal gl-mix-one c:min 1",
            "up-modify-goal gl-mix-kinds g:+ gl-mix-one",
            f"up-modify-goal gl-mix-total g:+ gl-have-{place}",
        ]
    actions += [
        "up-modify-goal gl-mix-rest g:= gl-wave-size",
        "up-modify-goal gl-mix-rest g:- gl-mix-first",
        "up-modify-goal gl-mix-rest g:- gl-mix-kinds",
        "up-modify-goal gl-mix-rest c:max 0",
        "up-modify-goal gl-mix-spread g:= gl-mix-total",
        "up-modify-goal gl-mix-spread g:- gl-mix-kinds",
        "up-modify-goal gl-mix-spread c:max 1",
        "up-modify-goal gl-mix-seen g:= gl-mix-first",
        "set-goal gl-mix-extra 0",
    ]
    for place in places:
        actions += [
            f"up-modify-goal gl-mix-one g:= gl-have-{place}",
            "up-modify-goal gl-mix-one c:min 1",
            "up-modify-goal gl-mix-seen g:+ gl-mix-one",
            f"up-modify-goal gl-mix-extra g:+ gl-have-{place}",
            "up-modify-goal gl-mix-extra g:- gl-mix-one",
            f"up-modify-goal gl-upto-{place} g:= gl-mix-extra",
            f"up-modify-goal gl-upto-{place} g:* gl-mix-rest",
            f"up-modify-goal gl-upto-{place} g:/ gl-mix-spread",
            f"up-modify-goal gl-upto-{place} g:+ gl-mix-seen",
            f"up-modify-goal gl-upto-{place} g:min gl-wave-size",
        ]
    return actions


def picks(picking: Picking) -> list[str]:
    """Return the actions that leave the soldiers of the wave in the search. They do not fit into one rule."""
    actions = [*_counted(picking), *_shared(picking.kinds)]
    actions += ["up-full-reset-search", *_search(picking, picking.first)]
    for place, kind in enumerate(picking.kinds, start=1):
        actions += _search(picking, [f"up-find-local c: {kind} c: {ALL}"])
        actions.append(f"up-remove-objects search-local object-data-index g:>= gl-upto-{place}")
    return actions
