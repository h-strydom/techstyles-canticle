"""Each record of a save keeps what this build does not know of it: it moves, changes and vanishes with its record."""

import base64
import json
import zlib
from dataclasses import replace
from itertools import count
from pathlib import Path
from typing import cast

import pytest
from melee_battles import battle, curse
from test_saves_across_versions import node, opened, written

from crucible.melee import progress, save_file
from crucible.melee.fought import Fought, Swapped, Taken
from crucible.melee.model import Enemy, Item
from crucible.melee.pay import Reward
from crucible.melee.save import Save
from crucible.mixing.model import Mix, Mixing, Moved, Swap
from crucible.mixing.model import Taken as Version
from crucible.report import Tally
from crucible.run.model import Run
from crucible.saves import transfer

# Under these names stands a mapping of the save and not a record.
MAPS = ("purse", "feats_paid", "owned", "upgrades", "raised", "beaten", "numbers", "course")


def full() -> Save:
    """Give a save with every kind of record, and twice wherever a list takes it."""
    rolled = replace(battle(), boons=(curse(), curse()), enemies=(Enemy("Franks", (curse(), curse())),) * 2)
    reward = Reward("item", 1, item=Item(1, "moderate", 0))
    taken = Taken("Goths", (Swapped("a", "b", "normal"),) * 2)
    fought = Fought(rolled, taken, True, defeated=(True, True), paid=(reward, reward), players=(Tally(), Tally()))
    mix = Mix("Goths", (Swap("a", "b"),) * 2, (Moved("c", "imperial"),) * 2, (Version("a", "improved"),) * 2)
    mixing = Mixing(mixes=(mix, replace(mix, civ="Franks")))
    cards = (curse(), curse())
    worn = (("a", "normal"),) * 2
    run = Run(1, "horde", (rolled, rolled), mixing=replace(mixing), cards=cards, picks=cards, worn=worn)
    return Save(
        current=rolled,
        previous=rolled,
        items=(Item(1, "moderate", 0),) * 2,
        mixing=mixing,
        run=run,
        prizes=(Item(1, "moderate", 0),) * 2,
        playing=rolled,
        playing_as=taken,
        battles=(fought, fought),
    )


def marked(raw: object, numbers: "count[int]") -> object:
    """Put a key of a later build into every record of a file, each with a value of its own."""
    if isinstance(raw, list):
        return [marked(each, numbers) for each in cast("list[object]", raw)]
    if not isinstance(raw, dict):
        return raw
    found = cast("dict[str, object]", raw)
    below = {name: value if name in MAPS else marked(value, numbers) for name, value in found.items()}
    return below | {"later": next(numbers)}


def marked_save(tmp_path: Path) -> tuple[dict[str, object], Save]:
    numbers = count()
    raw = cast("dict[str, object]", marked(written(full(), tmp_path / "save"), numbers))
    assert next(numbers) > 60  # every depth, not the top alone
    return raw, opened(raw, tmp_path / "save")


def test_equal_records_keep_each_its_own_keys_at_every_depth(tmp_path: Path) -> None:
    raw, save = marked_save(tmp_path)
    assert written(save, tmp_path / "again") == raw


def test_a_record_that_changes_keeps_its_keys(tmp_path: Path) -> None:
    raw, save = marked_save(tmp_path)
    changed = written(progress.set_difficulty(save, "hard"), tmp_path / "again")
    assert node(changed, "current")["difficulty"] == "hard"
    assert node(changed, "current") == {**node(raw, "current"), "difficulty": "hard"}


def test_a_record_that_is_deleted_takes_its_keys_and_no_others(tmp_path: Path) -> None:
    raw, save = marked_save(tmp_path)
    mixing = replace(save.mixing, mixes=save.mixing.keeping(Mix("Goths")))  # unchanged, so it goes
    left = written(replace(save, mixing=mixing), tmp_path / "again")
    assert node(left, "mixing")["mixes"] == [cast("list[object]", node(raw, "mixing")["mixes"])[1]]


def test_an_export_with_values_of_a_later_build_is_imported(tmp_path: Path) -> None:
    raw = written(full(), tmp_path / "save")
    later = {"share": 0.5, "note": "x" * 1000, "big": 10**30}
    node(raw, "mixing")["later"] = later
    again = transfer.read(transfer.export(opened(raw, tmp_path / "save")))
    assert node(written(again, tmp_path / "again"), "mixing")["later"] == later


@pytest.mark.parametrize("value", [0.5, "x" * 1000])
def test_what_this_build_knows_is_still_held_to_its_form(value: object, tmp_path: Path) -> None:
    raw = written(full(), tmp_path / "save")
    node(raw, "battles", 0, "taken")["map"] = value
    packed = transfer.TAG + base64.urlsafe_b64encode(zlib.compress(json.dumps(raw).encode())).decode()
    with pytest.raises(transfer.RefusedError):
        _ = transfer.read(packed)


def test_the_version_is_written_once(tmp_path: Path) -> None:
    assert written(full(), tmp_path / "save")["version"] == save_file.VERSION
