"""Keeps what a save holds and this build does not know, so that writing the save loses nothing of a later build.

A record that is only ever added, such as a battle of the past, is known again by what it holds, wherever it stands.
The rest is known by where it stands. A record that gave way to another one takes its unknown keys with it.
"""

import hashlib
import json
from collections.abc import Mapping
from typing import cast

# Under these names stands one record at a time, which another one takes the place of.
_REPLACED = ("current", "previous", "playing", "playing_as")
_BY_PLACE = ("mixes",)  # a list whose records change where they stand


def _mapping(value: object) -> dict[str, object] | None:
    return cast("dict[str, object]", value) if isinstance(value, dict) else None


def _by_what(record: object) -> str:
    return "=" + hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()


def _step(name: str, record: object) -> str:
    """Name a place. A run is told from the run before it by its seed."""
    found = _mapping(record)
    return f"{name}:{found.get('seed')}" if name == "run" and found else name


def _below(place: str, name: str, value: object) -> str:
    """Give the place of what stands under this name, or nothing where it is known by what it holds."""
    return "" if not place or name in _REPLACED else f"{place}/{_step(name, value)}"


def _of_list(place: str, at: int) -> str:
    return f"{place}/{at}" if place.rsplit("/", 1)[-1] in _BY_PLACE else ""


def set_aside(raw: object, known: object, place: str = ".") -> dict[str, object]:
    """Give what `raw` holds beyond `known`, which is what this build writes for what it read from it."""
    found: dict[str, object] = {}
    mine, ours = _mapping(raw), _mapping(known)
    if mine is not None and ours is not None:
        if extra := {name: value for name, value in mine.items() if name not in ours}:
            found[place or _by_what(ours)] = extra
        for name, value in ours.items():
            if name in mine:
                found |= set_aside(mine[name], value, _below(place, name, value))
    elif isinstance(raw, list) and isinstance(known, list):
        pairs = zip(cast("list[object]", raw), cast("list[object]", known), strict=False)
        for at, (one, other) in enumerate(pairs):
            found |= set_aside(one, other, _of_list(place, at))
    return found


def put_back(made: object, kept: Mapping[str, object], place: str = ".") -> object:
    """Give `made` with what was set aside. What this build writes itself wins."""
    if isinstance(made, list):
        return [put_back(each, kept, _of_list(place, at)) for at, each in enumerate(cast("list[object]", made))]
    found = _mapping(made)
    if found is None:
        return made
    extra = _mapping(kept.get(place or _by_what(found))) or {}
    return extra | {name: put_back(value, kept, _below(place, name, value)) for name, value in found.items()}
