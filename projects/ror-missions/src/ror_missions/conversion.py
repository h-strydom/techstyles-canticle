"""Says what each terrain and object of AoE1 DE becomes in Return of Rome.

conversion.json holds the table. The choices come from the owner's older converter. AoE1 DE is the only reference, so
everything without a true counterpart says why: `instead` for a substitute, and `left out` for nothing.
"""

import json
from functools import cache
from importlib.resources import files
from typing import TypedDict, cast

from ror_missions.cursor import UnreadableError

# Return of Rome has the same civilizations as AoE1 DE, in the same order. 0 is nobody.
CIVILIZATIONS = (
    *("", "EGYPTIAN-CIV", "GREEK-CIV", "BABYLONIAN-CIV", "ASSYRIAN-CIV", "MINOAN-CIV", "HITTITE-CIV"),
    *("PHOENICIAN-CIV", "SUMERIAN-CIV", "PERSIAN-CIV", "SHANG-CIV", "YAMATO-CIV", "CHOSON-CIV", "ROMAN-CIV"),
    *("CARTHAGIAN-CIV", "PALMYRAN-CIV", "MACEDONIAN-CIV"),
)

type _Row = dict[str, str | int]


class _Table(TypedDict):
    terrain: dict[str, _Row]
    objects: dict[str, _Row]
    switches: dict[str, dict[str, list[int]]]


@cache
def _table() -> _Table:
    text = files("ror_missions").joinpath("conversion.json").read_text(encoding="utf-8")
    return cast("_Table", json.loads(text))


def _row(part: dict[str, _Row], what: str, kind: int) -> _Row:
    try:
        return part[str(kind)]
    except KeyError:
        raise UnreadableError(f"The table does not say what {what} {kind} becomes.") from None


def terrains() -> list[int]:
    """Return every terrain of the original that the table knows."""
    return [int(kind) for kind in _table()["terrain"]]


def kinds() -> list[int]:
    """Return every kind of object of the original that the table knows."""
    return [int(kind) for kind in _table()["objects"]]


def new_terrain(kind: int) -> int:
    return int(_row(_table()["terrain"], "terrain", kind)["id"])


def left_out(kind: int) -> str:
    """Return why an object does not come to Return of Rome, or nothing when it does."""
    return str(_row(_table()["objects"], "object", kind).get("left out", ""))


def new_object(kind: int) -> int:
    return int(_row(_table()["objects"], "object", kind)["id"])


def new_direction(kind: int, direction: float, at: tuple[float, float] = (0.0, 0.0)) -> float:
    """Return where an object looks. The direction of scenery chooses its picture in Return of Rome.

    A row can name one frame for a kind, or how many frames there are, and then the directions of the original are
    counted round them. It can also name several frames to `spread`, and then the place `at` picks one of them.
    """
    row = _row(_table()["objects"], "object", kind)
    if "spread" in row:
        shapes = cast("list[int]", cast("object", row["spread"]))
        x, y = (int(each) for each in at)
        return float(shapes[((x * 73856093) ^ (y * 19349663)) // 16 % len(shapes)])
    if "frames" in row:
        return direction % int(row["frames"])
    return float(row.get("frame", direction))


def civilization(number: int) -> str:
    if not 1 <= number < len(CIVILIZATIONS):
        raise UnreadableError(f"We do not know civilization {number}.")
    return CIVILIZATIONS[number]


def switched(names: tuple[str, ...], what: str) -> tuple[int, ...]:
    """Return the ids of the buildings or technologies that a limit switches off.

    A building has another id in each age, so all of them belong to it. What it trains is never listed
    (decision 0016).
    """
    return tuple(each for name in names for each in _table()["switches"][name].get(what, ()))


def terrain_change(kind: int) -> str:
    """Return how a terrain differs in Return of Rome, or nothing when it is the same one."""
    row = _row(_table()["terrain"], "terrain", kind)
    return f"{row['name']} is {row['becomes']}: {row['instead']}" if "instead" in row else ""


def object_change(kind: int) -> str:
    """Return how an object differs in Return of Rome, or nothing when it is the same one."""
    row = _row(_table()["objects"], "object", kind)
    if "left out" in row:
        return f"{row['name']} is left out: {row['left out']}"
    return f"{row['name']} is {row['becomes']}: {row['instead']}" if "instead" in row else ""
