"""Builds every mission once, and gives the tests that read all of them what the built files hold.

Saving a scenario and reading it back takes some seconds each, so the answers are kept in the temporary folder, under
a name made of everything that goes into them. A changed source, table, mission or library makes another name. Test
files that run at the same time share the work: each mission is claimed by the one who builds it.
"""

import gc
import hashlib
import os
import pickle
import shutil
import sys
import tempfile
import time
import zlib
from collections.abc import Generator, Iterable
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import pytest
from mission_reading import MISSIONS

from ror_missions import layout
from ror_missions.comfort import switched_on
from ror_missions.written import Written, read_written
from scenarios.library import Trigger, opened

WORKERS = 4
UNUSED = 6 * 3600  # Seconds. So long another run may still read what it has made.
_REPOSITORY = Path(__file__).parents[3]
_INPUTS = ("projects/ror-missions/src", "tools/scenarios/src", "borrowed/aoe1-de", "uv.lock")


@dataclass(frozen=True)
class Condition:
    condition_type: int
    source_player: int
    unit_object: int
    timer: int


@dataclass(frozen=True)
class Effect:
    effect_type: int
    source_player: int
    target_player: int
    diplomacy: int
    tribute_list: int
    operation: int
    quantity: float


@dataclass(frozen=True)
class Read:
    """A trigger, as far as the tests of all missions ask about it."""

    name: str
    enabled: int
    looping: int
    conditions: tuple[Condition, ...]
    effects: tuple[Effect, ...]


@dataclass(frozen=True)
class Reading:
    written: Written
    triggers: tuple[Read, ...]
    owners: dict[int, int]  # The player of each object, by its number.
    locked: bool  # Nobody can change a stance by hand.


def readings(names: Iterable[str]) -> dict[str, Reading]:
    """Give what the built file of each mission holds, with our comfort and without texts."""
    asked = list(names)
    folder = _folder()
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        # First what nobody else is building, so that two runs at once share the work. Then wait for the rest.
        made = pool.map(_ensure, [folder] * len(asked), asked, [False] * len(asked))
        left = [name for name, done in zip(asked, made, strict=True) if not done]
        _ = list(pool.map(_ensure, [folder] * len(left), left, [True] * len(left)))
    return {name: cast("Reading", pickle.loads(zlib.decompress(_kept(folder, name).read_bytes()))) for name in asked}


def _content() -> str:
    digest = hashlib.sha256(sys.version.encode() + Path(__file__).read_bytes())
    for each in _INPUTS:
        root = _REPOSITORY / each
        files = [root] if root.is_file() else sorted(root.rglob("*"))
        for path in files:
            if path.is_file() and "__pycache__" not in path.parts:
                content = path.read_bytes()
                digest.update(f"{path.relative_to(_REPOSITORY).as_posix()} {len(content)}\n".encode() + content)
    return digest.hexdigest()[:16]


def _folder() -> Path:
    """Give the folder for what is made from today's content, and remove those that nobody has used for hours."""
    user = "" if sys.platform == "win32" else f"-{os.getuid()}"
    root = Path(tempfile.gettempdir(), f"canticle-built-missions{user}")
    folder = root / _content()
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.utime(folder)
    for other in root.iterdir():
        if other != folder and time.time() - other.stat().st_mtime > UNUSED:
            shutil.rmtree(other, ignore_errors=True)
    return folder


def _kept(folder: Path, name: str) -> Path:
    return folder / f"{name}.reading"


@contextmanager
def _claimed(path: Path, wait: bool) -> Generator[bool]:
    """Say whether this process alone may build now. Windows has no such claim here, so two may build the same."""
    with path.open("w") as lock:
        if sys.platform != "win32":
            import fcntl  # noqa: PLC0415 Windows has no such module, and the types want it inside the branch.

            try:
                fcntl.flock(lock, fcntl.LOCK_EX if wait else fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                yield False
                return
        yield True


def _ensure(folder: Path, name: str, wait: bool) -> bool:
    kept = _kept(folder, name)
    if kept.is_file():
        return True
    with _claimed(folder / f"{name}.lock", wait) as mine:
        if not mine:
            return False
        if not kept.is_file():
            part = kept.with_suffix(f".{os.getpid()}")
            _ = part.write_bytes(zlib.compress(pickle.dumps(_build(name)), 1))
            _ = part.replace(kept)  # At once, so that nobody reads half of it.
    return True


def _build(name: str) -> Reading:
    """Run in a process of its own, which ends with the run.

    The library makes millions of objects for one file, and collecting garbage in between costs a third of the time.
    """
    gc.disable()
    pytest.MonkeyPatch().setattr(
        layout, "version", str
    )  # As in all tests (conftest.py): the number grows with each commit, and no reader asks for it.
    with tempfile.TemporaryDirectory() as folder:
        path = layout.convert(MISSIONS[name], Path(folder), switched_on())
        found = _read(path)
    _ = gc.collect()
    return found


def _read(path: Path) -> Reading:
    scenario = opened(path)  # Keep it: the library forgets a scenario that nobody holds.
    return Reading(
        written=read_written(path),
        triggers=tuple(_trigger(each) for each in cast("list[Trigger]", scenario.trigger_manager.triggers)),
        locked=bool(scenario.option_manager.lock_teams),
        owners={unit.reference_id: owner for owner, units in enumerate(scenario.unit_manager.units) for unit in units},
    )


def _trigger(trigger: Trigger) -> Read:
    return Read(
        name=trigger.name,
        enabled=trigger.enabled,
        looping=trigger.looping,
        conditions=tuple(
            Condition(each.condition_type, each.source_player, each.unit_object, each.timer)
            for each in trigger.conditions
        ),
        effects=tuple(
            Effect(
                each.effect_type,
                each.source_player,
                each.target_player,
                each.diplomacy,
                each.tribute_list,
                each.operation,
                each.quantity,
            )
            for each in trigger.effects
        ),
    )
