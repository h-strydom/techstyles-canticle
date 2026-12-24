"""Finds every stored field that differs between two scenario files, in its value or only in its bytes."""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path

from scenarios.library import AFTER_THE_FIELDS, AFTER_THE_PACKED_PART, Leaf, Node, Stored, stored_in

# They can hold the text of an AI, so they are only compared as a whole (OPP-2).
HIDDEN = frozenset(
    {
        *("Files", "PlayerDataTwo.ai_files", "PlayerDataTwo.ai_names", "PlayerDataTwo.strings"),
        *(AFTER_THE_FIELDS, AFTER_THE_PACKED_PART),
    }
)
LONGEST_TEXT = 60
SHOWN_BYTES = 8


class Missing:
    """Stands for a field that one of the files does not have."""


MISSING = Missing()
type Side = Node | Missing


@dataclass(frozen=True)
class Difference:
    """One field with its place in the file, and what each file has there, ready to show on any output."""

    place: str
    first: str
    second: str


def _shown(leaf: Leaf | None) -> str:
    if leaf is None:
        return "(not there)"
    text = ascii(leaf.value)  # Not every output knows every letter.
    return text if len(text) <= LONGEST_TEXT else f"{text[: LONGEST_TEXT - 3]}..."


def _in_leaves(first: Leaf, second: Leaf, place: str) -> Difference:
    """Show both values, or the bytes from the first other one on when the values look the same."""
    one, two = _shown(first), _shown(second)
    if one != two:
        return Difference(place, one, two)
    start = next((i for i, (a, b) in enumerate(zip(first.raw, second.raw, strict=False)) if a != b), None)
    start = min(len(first.raw), len(second.raw)) if start is None else start
    sides = (side.raw[start : start + SHOWN_BYTES].hex(" ") or "nothing" for side in (first, second))
    what = "same value, other bytes" if repr(first.value) == repr(second.value) else "a long value"
    left, right = (f"{one} ({what} from {start}: {side})" for side in sides)
    return Difference(place, left, right)


def _in_fields(first: Mapping[str, Node], second: Mapping[str, Node], place: str) -> Iterator[Difference]:
    for name in dict.fromkeys((*first, *second)):
        inside = f"{place}.{name}" if place else name
        yield from between(first.get(name, MISSING), second.get(name, MISSING), inside)


def _in_lists(first: list[Node], second: list[Node], place: str) -> Iterator[Difference]:
    if len(first) != len(second):
        yield Difference(f"{place} (length)", str(len(first)), str(len(second)))
    for index in range(max(len(first), len(second))):
        left = first[index] if index < len(first) else MISSING
        right = second[index] if index < len(second) else MISSING
        yield from between(left, right, f"{place}[{index}]")


def _same(first: Side, second: Side) -> bool:
    """Say whether two sides hold the same bytes in the same fields."""
    if isinstance(first, Leaf) and isinstance(second, Leaf):
        return first.raw == second.raw
    if isinstance(first, list) and isinstance(second, list):
        return len(first) == len(second) and all(map(_same, first, second))
    if isinstance(first, dict) and isinstance(second, dict):
        return first.keys() == second.keys() and all(_same(first[name], second[name]) for name in first)
    return isinstance(first, Missing) and isinstance(second, Missing)


def between(first: Side, second: Side, place: str) -> Iterator[Difference]:
    """Give each difference between two sides, from the inside of both. A side that is missing counts as empty."""
    if place in HIDDEN:
        if not _same(first, second):
            yield Difference(place, "(hidden)", "(hidden, differs)")
    elif isinstance(first, dict) or isinstance(second, dict):
        yield from _in_fields(
            first if isinstance(first, dict) else {}, second if isinstance(second, dict) else {}, place
        )
    elif isinstance(first, list) or isinstance(second, list):
        yield from _in_lists(_as_list(first), _as_list(second), place)
    elif isinstance(first, Leaf) and isinstance(second, Leaf):
        if first.raw != second.raw:
            yield _in_leaves(first, second, place)
    elif not (isinstance(first, Missing) and isinstance(second, Missing)):
        yield Difference(place, *(_shown(side if isinstance(side, Leaf) else None) for side in (first, second)))


def _as_list(side: Side) -> list[Node]:
    """Return the items. The library keeps some lists with one item as the bare item."""
    if isinstance(side, list):
        return side
    return [] if isinstance(side, Missing) else [side]


def between_stored(first: Stored, second: Stored) -> list[Difference]:
    """Return every difference between what two files hold. At the end, both are compared as a whole."""
    found = list(_in_fields(first.tree, second.tree, ""))
    if not found and first.content != second.content:
        found = [Difference("(the whole content)", "(no field shows it)", "(differs)")]
    return found


def between_files(first: Path, second: Path) -> tuple[tuple[str, str], list[Difference]]:
    """Return the versions of the two scenario files, and every difference.

    Raises:
        UnreadableError: the library cannot read one of them.
    """
    one, two = stored_in(first), stored_in(second)
    return (one.version, two.version), between_stored(one, two)
