"""The save as one JSON file. It is written beside the old one and then put in its place, so it is never half.

Until others have the game, a new version may not read an old save. Then it says so, keeps the old file under
another name, and starts anew.
"""

import json
import os
import tempfile
from dataclasses import asdict, dataclass
from enum import Enum
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.goals import CONQUER, GOALS
from crucible.melee.model import Chosen, Enemy, Item, Rolled, Side
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.save import Save
from crucible.mixing.model import Mixing
from crucible.mixing.stored import StoredMixing, mixing

VERSION = 1


@dataclass(frozen=True)
class Loaded:
    """The save, and what the player must be told. No save: the file could not be opened, so write nothing."""

    save: Save | None
    said: str = ""


def _plain(value: object) -> str:
    if isinstance(value, Enum):
        return str(cast("object", value.value))
    raise TypeError(f"{value!r} cannot be written.")


def write(save: Save, path: Path) -> None:
    """Write the whole save.

    Raises:
        OSError: the file could not be written. The old one stays.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    number, name = tempfile.mkstemp(prefix=f"{path.name}.", suffix=".new", dir=path.parent)
    fresh = Path(name)
    try:
        with os.fdopen(number, "w", encoding="utf-8") as file:
            json.dump({"version": VERSION, **asdict(save)}, file, default=_plain, indent=1)
            file.flush()
            os.fsync(file.fileno())
        _ = fresh.replace(path)
    finally:
        fresh.unlink(missing_ok=True)


class _Chosen(TypedDict):
    id: str
    name: str
    level: int
    points: int


class _Enemy(TypedDict):
    civ: str
    curses: list[_Chosen]


class _Item(TypedDict):
    seed: int
    difficulty: str
    potential: int


class _Rolled(TypedDict):
    number: int
    seed: int
    difficulty: str
    potential: int
    side: str
    enemies: list[_Enemy]
    ally: str
    globals: list[_Chosen]
    boons: list[_Chosen]
    goal: NotRequired[str]  # a save from before the goals has none


class _Save(TypedDict):
    rolls: int
    current: _Rolled | None
    previous: _Rolled | None
    playing: _Rolled | None
    mark: int
    potential_max: int
    won: int
    lost: int
    wins: int
    runs: int
    purse: dict[str, int]
    items: list[_Item]
    mixing: NotRequired[StoredMixing]  # a save from before mixing has none


def _chosen(raw: list[_Chosen]) -> tuple[Chosen, ...]:
    return tuple(Chosen(str(c["id"]), str(c["name"]), int(c["level"]), int(c["points"])) for c in raw)


def _rolled(raw: _Rolled | None) -> Rolled | None:
    """Convert each value, so that a wrong one is found here and not in the middle of the game."""
    if raw is None:
        return None
    if raw["difficulty"] not in DIFFICULTIES or not raw["enemies"]:
        raise ValueError("No battle of this game.")
    return Rolled(
        number=int(raw["number"]),
        seed=int(raw["seed"]),
        difficulty=raw["difficulty"],
        potential=int(raw["potential"]),
        side=Side(raw["side"]),
        enemies=tuple(Enemy(str(e["civ"]), _chosen(e["curses"])) for e in raw["enemies"]),
        ally=str(raw["ally"]),
        globals=_chosen(raw["globals"]),
        boons=_chosen(raw["boons"]),
        goal=GOALS[raw.get("goal", CONQUER.id)].id,
    )


def _save(raw: _Save) -> Save:
    return Save(
        rolls=int(raw["rolls"]),
        current=_rolled(raw["current"]),
        previous=_rolled(raw["previous"]),
        playing=_rolled(raw["playing"]),
        mark=int(raw["mark"]),
        potential_max=int(raw["potential_max"]),
        won=int(raw["won"]),
        lost=int(raw["lost"]),
        wins=int(raw["wins"]),
        runs=int(raw["runs"]),
        purse={str(key): int(value) for key, value in raw["purse"].items()},
        items=tuple(Item(int(i["seed"]), str(i["difficulty"]), int(i["potential"])) for i in raw["items"]),
        mixing=mixing(raw["mixing"]) if "mixing" in raw else Mixing(),
    )


def _set_aside(path: Path, why: str) -> Loaded:
    number = 1
    while (kept := path.with_name(f"{path.name}.old-{number}")).exists():
        number += 1
    try:
        _ = path.rename(kept)
    except OSError as error:
        return Loaded(None, f"The save {why}, and it cannot be moved away: {error}")
    return Loaded(Save(), f"The save {why}. It is kept as {kept.name}, and you start anew.")


def read(path: Path) -> Loaded:
    """Read the save. It does not fail: what is wrong is said."""
    try:
        content = path.read_bytes()
    except FileNotFoundError:
        return Loaded(Save())
    except OSError as error:
        return Loaded(None, f"The save cannot be opened: {error}")
    try:
        raw = cast("object", json.loads(content))
        if not isinstance(raw, dict):
            return _set_aside(path, "is damaged")
        if cast("dict[str, object]", raw).get("version") != VERSION:
            return _set_aside(path, "is of another version of Crucible")
        return Loaded(_save(cast("_Save", cast("object", raw))))
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError, RecursionError):
        return _set_aside(path, "is damaged")
