"""Finds every stored field that differs between two scenario files."""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path

from scenarios.library import Fields, Value, contents, stored_in

# They can hold the text of an AI, so they are only compared as a whole (OPP-2).
HIDDEN = frozenset({"Files", "PlayerDataTwo.ai_files", "PlayerDataTwo.ai_names", "PlayerDataTwo.strings"})
LONGEST_TEXT = 60


class Missing:
    """Stands for a field that one of the files does not have."""


MISSING = Missing()
type Side = Value | Missing


@dataclass(frozen=True)
class Difference:
    """One field with its place in the file, and what each file has there, ready to show."""

    place: str
    first: str
    second: str


def _shown(value: Side) -> str:
    if isinstance(value, Missing):
        return "(not there)"
    if isinstance(value, dict):
        return "(a whole structure)"
    text = repr(value)
    return text if len(text) <= LONGEST_TEXT else f"{text[: LONGEST_TEXT - 3]}..."


def _in_fields(first: Mapping[str, Value], second: Mapping[str, Value], place: str) -> Iterator[Difference]:
    for name in dict.fromkeys((*first, *second)):
        yield from between(first.get(name, MISSING), second.get(name, MISSING), f"{place}.{name}")


def _in_lists(first: list[Value], second: list[Value], place: str) -> Iterator[Difference]:
    if len(first) != len(second):
        yield Difference(f"{place} (length)", str(len(first)), str(len(second)))
    for index in range(max(len(first), len(second))):
        left = first[index] if index < len(first) else MISSING
        right = second[index] if index < len(second) else MISSING
        yield from between(left, right, f"{place}[{index}]")


def between(first: Side, second: Side, place: str) -> Iterator[Difference]:
    """Give each difference between two values, from the inside of both."""
    if repr(first) == repr(second):  # The text, because "not a number" does not equal itself.
        return
    if place in HIDDEN:
        yield Difference(place, "(hidden)", "(hidden, differs)")
    elif isinstance(first, dict) and isinstance(second, dict):
        yield from _in_fields(first, second, place)
    elif isinstance(first, list) and isinstance(second, list):
        yield from _in_lists(first, second, place)
    else:
        yield Difference(place, _shown(first), _shown(second))


def _in_sections(first: dict[str, Fields], second: dict[str, Fields]) -> Iterator[Difference]:
    for name in dict.fromkeys((*first, *second)):
        yield from between(first.get(name, MISSING), second.get(name, MISSING), name)


def between_files(first: Path, second: Path) -> tuple[tuple[str, str], list[Difference]]:
    """Return the versions of the two scenario files, and every difference."""
    one, two = stored_in(first), stored_in(second)
    return (one.version, two.version), list(_in_sections(contents(one), contents(two)))
