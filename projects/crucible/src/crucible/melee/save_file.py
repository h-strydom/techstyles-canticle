"""The save as one JSON file. It is written beside the old one and then put in its place, so it is never half.

A save of every version before is read, as the player's saves have to live through the program's changes. What a
save holds and this build does not know is kept and written back. A save of a later version is not read and
not touched.
"""

import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.melee.fought_stored import StoredFought, StoredItem, StoredTaken, fought, item, taken
from crucible.melee.items import RARITIES
from crucible.melee.model import Rolled
from crucible.melee.save import Save
from crucible.melee.stored import StoredRolled, rolled
from crucible.melee.unknown import carried, plain
from crucible.mixing.model import FIRST, Mixing
from crucible.mixing.stored import StoredMixing, mixing
from crucible.run.stored import StoredRun, run

# 1 was the first form, 2 that of the Glory Store, with civilizations kept another way, and 3 that of the feats,
# with civilizations as in 1. 4 joins them. 5 is 4 with a run open, which a build of 4 could not play: it says so.
VERSION = 5
_WITHOUT_RUN = 4
READABLE = (1, 2, 3, _WITHOUT_RUN, VERSION)
_FIRST_FORM = (1, 3)  # their civilizations are converted, and no screen could change them


@dataclass(frozen=True)
class Loaded:
    """The save, and what the player must be told. No save: the file could not be opened, so write nothing."""

    save: Save | None
    said: str = ""


def stored(save: Save, *, later: bool = True) -> dict[str, object]:
    """Give all that the file of a save holds. Without `later`, without what this build does not know."""
    version = VERSION if save.run else _WITHOUT_RUN
    return {"version": version, **cast("dict[str, object]", plain(save, later=later))}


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
            json.dump(stored(save), file, separators=(",", ":"))
            file.flush()
            os.fsync(file.fileno())
        _ = fresh.replace(path)
    finally:
        fresh.unlink(missing_ok=True)


class _Save(TypedDict):
    rolls: int
    current: StoredRolled | None
    previous: StoredRolled | None
    playing: StoredRolled | None
    mark: int
    potential_max: int
    won: int
    lost: int
    wins: int
    runs: int
    purse: dict[str, int]
    items: list[StoredItem]
    owned: NotRequired[dict[str, str]]  # nor one from before there were items to own
    worn: NotRequired[list[str]]
    mixing: StoredMixing
    run: StoredRun | None
    prizes: NotRequired[list[StoredItem]]  # nor one from before the themes
    name: NotRequired[str]  # a save from before there were several saves has none
    dry: NotRequired[int]  # nor one from before an item was certain
    played: NotRequired[str]
    upgrades: NotRequired[dict[str, int]]  # nor one from before the Glory Store these two
    mastered: NotRequired[list[str]]
    refunded: NotRequired[int]  # nor one from before the Crown Shop
    opened: NotRequired[list[str]]
    playing_as: NotRequired[StoredTaken | None]  # nor one from before the battles of the past were kept
    battles: NotRequired[list[StoredFought]]
    feats_paid: NotRequired[dict[str, list[int]]]  # nor one from before the feats
    runs_started: NotRequired[int]
    runs_finished: NotRequired[int]
    run_battles: NotRequired[list[StoredFought]]
    accepted: NotRequired[list[str]]
    potential: NotRequired[int | None]  # nor one from before they could be chosen these
    chaos: NotRequired[int]
    asked: NotRequired[str]


def _rolled(raw: StoredRolled | None) -> Rolled | None:
    return None if raw is None else rolled(raw)


def _owned(raw: dict[str, str]) -> dict[str, str]:
    if any(rarity not in RARITIES for rarity in raw.values()):
        raise ValueError("No rarity of this game.")
    return {str(name): str(rarity) for name, rarity in raw.items()}


def _save(raw: _Save) -> Save:
    return Save(
        rolls=int(raw["rolls"]),
        current=_rolled(raw["current"]),
        previous=_rolled(raw["previous"]),
        playing=_rolled(raw["playing"]),
        mark=int(raw["mark"]),
        potential_max=int(raw["potential_max"]),
        potential=None if (potential := raw.get("potential")) is None else int(potential),
        chaos=int(raw.get("chaos", 0)),
        asked=str(raw.get("asked", "")),
        won=int(raw["won"]),
        lost=int(raw["lost"]),
        dry=int(raw.get("dry", 0)),
        wins=int(raw["wins"]),
        runs=int(raw["runs"]),
        purse={str(key): int(value) for key, value in raw["purse"].items()},
        items=tuple(map(item, raw["items"])),
        owned=_owned(raw.get("owned", {})),
        worn=tuple(str(each) for each in raw.get("worn", [])),
        playing_as=taken(had) if (had := raw.get("playing_as")) else None,
        battles=tuple(map(fought, raw.get("battles", []))),
        feats_paid={str(key): tuple(map(int, steps)) for key, steps in raw.get("feats_paid", {}).items()},
        runs_started=int(raw.get("runs_started", 0)),
        runs_finished=int(raw.get("runs_finished", 0)),
        run_battles=tuple(map(fought, raw.get("run_battles", []))),
        accepted=tuple(str(each) for each in raw.get("accepted", ())),
        prizes=tuple(map(item, raw.get("prizes", []))),
        mixing=mixing(raw["mixing"]) if "mixing" in raw else Mixing(),
        run=run(stored) if (stored := raw.get("run")) else None,
        name=str(raw.get("name", "")),
        played=str(raw.get("played", "")),
        upgrades={str(key): int(value) for key, value in raw.get("upgrades", {}).items()},
        mastered=tuple(str(each) for each in raw.get("mastered", ())),
        refunded=int(raw.get("refunded", 0)),
        opened=tuple(str(each) for each in raw.get("opened", ())),
    )


class OtherVersionError(ValueError):
    """The save is of another version of Crucible."""


class NewerVersionError(OtherVersionError):
    """The save is of a later version than this program writes. It is not touched: a newer program opens it."""


# What reading a damaged save can end in.
DAMAGE = (ValueError, KeyError, TypeError, AttributeError, OverflowError, RecursionError)


def parse(content: bytes) -> Save:
    """Make the save that stands in the content of a file.

    Raises:
        OtherVersionError: it is of another version. Any other of `DAMAGE`: it is damaged.
    """
    raw = cast("object", json.loads(content))
    if not isinstance(raw, dict):
        raise TypeError("No save.")
    found = in_todays_form(cast("dict[str, object]", raw))
    return carried(found, _save(cast("_Save", cast("object", found))))


def in_todays_form(raw: dict[str, object]) -> dict[str, object]:
    """Give what a file holds without its version, as a save of today would hold it.

    Raises:
        OtherVersionError: it is of a version that is not read.
    """
    found = dict(raw)
    version = found.pop("version", None)
    if type(version) is int and version > VERSION:
        raise NewerVersionError("A newer version.")
    if type(version) is not int or version not in READABLE:
        raise OtherVersionError("Another version.")
    if version not in _FIRST_FORM:
        return found
    # The civilization that was played is the main one, and no screen could open a run then.
    before = cast("dict[str, object]", found.get("mixing", {}))
    kept: dict[str, object] = {"civ": before.get("civ", FIRST), "mixes": [], "raised": {}, "beaten": {}}
    kept["unlocked"] = before.get("unlocked", [])
    return {**found, "mixing": kept, "run": None}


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
        return Loaded(parse(content))
    except NewerVersionError:
        return Loaded(None, "This save was made by a newer Crucible. It is left as it is. Update the program.")
    except OtherVersionError:
        return _set_aside(path, "is of another version of Crucible")
    except DAMAGE:
        return _set_aside(path, "is damaged")
