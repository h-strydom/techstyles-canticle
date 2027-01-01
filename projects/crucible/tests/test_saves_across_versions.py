"""A save that another version of Crucible wrote, or will read, loses nothing.

`data/save_v1.json` to `save_v3.json` were written by the code of those versions, each by playing two battles and
rolling a third.
"""

import json
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from melee_battles import PRICES
from test_fought import fought
from test_melee_save import played, rolled
from test_saves import desk_of

from crucible.melee import progress, save_file
from crucible.melee.save import Save
from crucible.saves import transfer
from crucible.saves.shelf import Shelf
from crucible.screen import start

DATA = Path(__file__).parent / "data"
VERSIONS = (1, 2, 3)


def node(raw: object, *path: str | int) -> dict[str, object]:
    """Give the record that stands there in the file."""
    for step in path:
        raw = cast("list[object]", raw)[step] if isinstance(step, int) else cast("dict[str, object]", raw)[step]
    return cast("dict[str, object]", raw)


def old(version: int) -> bytes:
    return (DATA / f"save_v{version}.json").read_bytes()


def written(save: Save, path: Path) -> dict[str, object]:
    save_file.write(save, path)
    return node(cast("object", json.loads(path.read_text(encoding="utf-8"))))


def opened(raw: dict[str, object], path: Path) -> Save:
    _ = path.write_text(json.dumps(raw), encoding="utf-8")
    found = save_file.read(path).save
    assert found is not None
    return found


@pytest.mark.parametrize("version", VERSIONS)
def test_a_save_of_an_older_version_keeps_all_it_had(version: int, tmp_path: Path) -> None:
    before = node(cast("object", json.loads(old(version))))
    after = written(save_file.parse(old(version)), tmp_path / "save")
    assert after["version"] == 4  # none of them holds an open run, which alone needs a newer build
    for name in ("purse", "won", "rolls", "current", "potential_max"):
        assert name != "current" or after[name], name
        if name != "current":
            assert after[name] == before[name], name
    for name in before.keys() - {"version", "mixing", "run", "current", "previous", "battles", "items"}:
        assert after[name] == before[name], name
    # An item gains its place on the list of items, and keeps what it was drawn with.
    drawn = zip(cast("list[object]", before["items"]), cast("list[object]", after["items"]), strict=True)
    assert all(node(kept).items() >= node(had).items() for had, kept in drawn)
    assert node(after, "mixing")["civ"] == node(before, "mixing").get("civ", node(after, "mixing")["civ"])


@pytest.mark.parametrize("version", VERSIONS)
def test_it_is_imported_from_an_export_of_its_version(version: int) -> None:
    content = old(version)
    assert transfer._checked(content)[0] == save_file.parse(content)  # pyright: ignore[reportPrivateUsage] the text is made by the old version


@pytest.mark.parametrize("version", VERSIONS)
def test_it_opens_at_the_table_and_is_played_on(version: int, tmp_path: Path) -> None:
    name = Shelf(tmp_path).add(save_file.parse(old(version)))
    desk = desk_of(tmp_path)
    assert desk.open(name).opened
    assert desk.table().screen().board is not None


def test_a_later_version_is_not_read() -> None:
    with pytest.raises(save_file.OtherVersionError):
        _ = save_file.parse(json.dumps({"version": save_file.VERSION + 1}).encode())


def from_a_later_build(tmp_path: Path) -> Save:
    """Give a save with a key that this build does not know, at several depths."""
    raw = written(rolled(fought(), 5), tmp_path / "save")
    raw["later"] = {"deep": [1, 2]}
    node(raw, "mixing")["later"] = 3
    node(raw, "battles", 0)["later"] = "of the first battle"
    node(raw, "battles", 0, "taken")["later"] = 4
    node(raw, "current")["later"] = "of this roll"
    return opened(raw, tmp_path / "save")


def assert_kept(raw: dict[str, object]) -> None:
    assert raw["later"] == {"deep": [1, 2]}
    assert node(raw, "mixing")["later"] == 3
    assert node(raw, "battles", 0)["later"] == "of the first battle"
    assert node(raw, "battles", 0, "taken")["later"] == 4


def test_what_this_build_does_not_know_stays_through_play(tmp_path: Path) -> None:
    save = from_a_later_build(tmp_path)
    assert node(written(save, tmp_path / "save"), "current")["later"] == "of this roll"
    save, result = played(save)  # another roll, and a second battle
    save = replace(progress.settle(save, result, PRICES)[0], name="Another")
    raw = written(rolled(save, 8), tmp_path / "save")
    assert_kept(raw)
    assert len(save.battles) == 2
    assert "later" not in node(raw, "battles", 1)
    assert "later" not in node(raw, "current")  # another roll


def test_it_stays_through_an_export_and_an_import(tmp_path: Path) -> None:
    again = transfer.read(transfer.export(from_a_later_build(tmp_path)))
    assert_kept(written(again, tmp_path / "other"))


def test_an_export_that_no_import_would_take_is_not_written(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    desk = start.desk(None, tmp_path)
    assert desk.new_game().opened
    (line,) = desk.home().saves
    monkeypatch.setattr(transfer, "MAX_TEXT", 100)
    made = desk.export(line.id)
    assert (made.text, "large" in made.said) == ("", True)
    target = tmp_path / "out.crucible"
    _ = desk.export_to(line.id, target)
    assert not target.exists()
