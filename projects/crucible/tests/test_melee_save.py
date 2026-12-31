"""Rolling, playing, and the file that keeps it."""

import json
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from melee_battles import LIVE, PRICES

from crucible.melee import progress, save_file
from crucible.melee.model import Setup
from crucible.melee.progress import Result
from crucible.melee.save import Save


def rolled(save: Save, seed: int = 1, difficulty: str = "moderate") -> Save:
    return progress.roll_next(save, LIVE, PRICES, Setup(seed, difficulty))


def played(save: Save, *, win: bool = True) -> tuple[Save, Result]:
    save = progress.start(rolled(save, seed=save.rolls + 1))
    assert save.playing is not None
    return save, Result(save.mark, won=win)


def test_the_last_roll_can_be_brought_back() -> None:
    first = rolled(Save(), 1)
    second = rolled(first, 2)
    back = progress.bring_back(second)
    assert back.current == first.current
    assert progress.bring_back(back).current == second.current
    assert progress.bring_back(first) == first  # there is nothing before the first


def test_a_result_is_counted_once() -> None:
    save, result = played(Save())
    once, paid = progress.settle(save, result, PRICES)
    again, more = progress.settle(once, result, PRICES)
    assert paid
    assert more == []
    assert again == once
    assert once.won == 1
    assert once.current is None


def test_the_battle_is_paid_as_it_was_started() -> None:
    save, result = played(Save())
    _, plain = progress.settle(save, result, PRICES)
    changed = rolled(progress.set_difficulty(save, "extreme"), 99, "extreme")
    after, paid = progress.settle(changed, result, PRICES)
    assert paid == plain
    assert after.current == changed.current  # the newer roll stays
    assert after.previous is None  # the played battle cannot be brought back


def test_three_wins_open_a_crucible_run_and_a_loss_takes_nothing() -> None:
    save = Save()
    for win in (True, True, False, True):
        save, result = played(save, win=win)
        save, _ = progress.settle(save, result, PRICES)
    assert (save.won, save.lost, save.wins, save.runs) == (3, 1, 0, 1)
    assert save.purse["glory"] > 0


def test_potential_opens_one_step_at_a_time() -> None:
    with pytest.raises(ValueError, match="not open"):
        _ = progress.roll_next(Save(), LIVE, PRICES, Setup(1, "hard", potential=1))
    save, result = played(Save())
    save, _ = progress.settle(save, result, PRICES)
    assert save.potential_max == 1
    save, result = played(save)  # a win below the highest opens nothing
    save, _ = progress.settle(save, result, PRICES)
    assert save.potential_max == 1


def full() -> Save:
    save, _ = played(replace(Save(), purse={"shards:Franks": 4}))
    return rolled(save, 5)


def test_a_written_save_is_read_back(tmp_path: Path) -> None:
    path = tmp_path / "new folder" / "melee.json"
    assert save_file.read(path) == save_file.Loaded(Save())
    save = full()
    save_file.write(save, path)
    assert save_file.read(path) == save_file.Loaded(save)
    assert [each.name for each in path.parent.iterdir()] == ["melee.json"]


def test_a_write_that_breaks_off_leaves_the_old_save(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "melee.json"
    save_file.write(Save(), path)

    def broken(*_: object) -> None:
        raise OSError("the disk is full")

    monkeypatch.setattr("os.fsync", broken)
    with pytest.raises(OSError, match="full"):
        save_file.write(full(), path)
    assert save_file.read(path).save == Save()


@pytest.mark.parametrize(
    "content",
    [b"", b"{half", b"[1]", b"\xff\xfe\x00", b'{"version": 0}', b'{"version": 1}', b"[" * 100_000],
)
def test_a_save_that_cannot_be_read_is_said_and_kept(tmp_path: Path, content: bytes) -> None:
    path = tmp_path / "melee.json"
    for number in (1, 2):
        _ = path.write_bytes(content)
        found = save_file.read(path)
        assert found.save == Save()
        assert f"melee.json.old-{number}" in found.said
        assert (tmp_path / f"melee.json.old-{number}").read_bytes() == content


def test_a_wrong_value_in_a_battle_is_found_when_reading(tmp_path: Path) -> None:
    path = tmp_path / "melee.json"
    save_file.write(full(), path)
    raw = cast("dict[str, dict[str, str]]", json.loads(path.read_text(encoding="utf-8")))
    raw["current"]["difficulty"] = "impossible"
    _ = path.write_text(json.dumps(raw), encoding="utf-8")
    assert save_file.read(path).said


def test_a_number_without_end_is_damage_too(tmp_path: Path) -> None:
    path = tmp_path / "melee.json"
    save_file.write(full(), path)
    _ = path.write_text(path.read_text(encoding="utf-8").replace('"rolls":2', '"rolls":Infinity'), encoding="utf-8")
    assert save_file.read(path).said


def test_a_file_that_cannot_be_opened_is_left_alone(tmp_path: Path) -> None:
    found = save_file.read(tmp_path)  # a folder cannot be read as a file
    assert found.save is None
    assert found.said
    assert tmp_path.is_dir()


def test_the_save_of_a_later_version_is_left_where_it_is_and_nothing_calls_it_damaged(tmp_path: Path) -> None:
    path = tmp_path / "melee.json"
    content = json.dumps({"version": save_file.VERSION + 1, "a_later": "form"}).encode()
    _ = path.write_bytes(content)

    found = save_file.read(path)

    assert found.save is None  # so nothing is written over it
    assert "newer" in found.said
    assert "damaged" not in found.said
    assert [each.name for each in tmp_path.iterdir()] == ["melee.json"]
    assert path.read_bytes() == content
