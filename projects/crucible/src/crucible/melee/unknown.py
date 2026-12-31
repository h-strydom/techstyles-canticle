"""Reads and writes what a save holds beyond what this build knows, so that writing loses nothing of a later build."""

from collections.abc import Mapping
from dataclasses import fields, replace
from enum import Enum
from typing import cast

from crucible.record import Record


def _names(record: Record) -> list[str]:
    return [each.name for each in fields(record) if each.name != "unknown"]


def carried[T](raw: object, made: T) -> T:
    """Give `made`, as it was just read from `raw`, with each record holding what only `raw` has of it."""
    found = cast("object", made)
    if isinstance(found, tuple) and isinstance(raw, list):
        pairs = zip(cast("list[object]", raw), cast("tuple[object, ...]", found), strict=True)
        return cast("T", tuple(carried(one, other) for one, other in pairs))
    if not isinstance(made, Record) or not isinstance(raw, dict):
        return made
    given = cast("dict[str, object]", raw)
    names = _names(made)
    changes = {name: carried(given[name], cast("object", getattr(made, name))) for name in names if name in given}
    unknown = {name: value for name, value in given.items() if name not in names}
    return cast("T", replace(made, **changes, unknown=unknown))


def plain(value: object, *, later: bool = True) -> object:
    """Give a record as the file holds it. Without `later`, only what this build knows.

    Raises:
        TypeError: it holds what a file cannot, such as a dataclass that is not a `Record`.
    """
    if isinstance(value, Record):
        mine = {name: plain(cast("object", getattr(value, name)), later=later) for name in _names(value)}
        return {**value.unknown, **mine} if later else mine
    if isinstance(value, Enum):
        return plain(cast("object", value.value))
    if isinstance(value, tuple | list):
        return [plain(each, later=later) for each in cast("tuple[object, ...]", value)]
    if isinstance(value, Mapping):
        return {key: plain(each, later=later) for key, each in cast("Mapping[str, object]", value).items()}
    if value is None or isinstance(value, str | int | float):
        return value
    raise TypeError(f"{value!r} cannot be written.")
