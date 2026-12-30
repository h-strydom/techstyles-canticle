"""Finds the player's folder among made-up folders, and sees the game among the programs."""

import os
from pathlib import Path

import pytest

from userfolder.profile import NoProfileError, find_profile
from userfolder.running import game_runs


def _used(path: Path, when: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_bytes(b"")
    for each in (path, path.parent):
        os.utime(each, (when, when))


def test_takes_the_folder_that_was_used_last_and_never_0(tmp_path: Path) -> None:
    tmp_path = tmp_path / "Age of Empires 2 DE"
    _used(tmp_path / "0" / "profile" / "Player.nfp", 9000)
    _used(tmp_path / "111" / "profile" / "Player.nfp", 5000)
    (tmp_path / "logs").mkdir()
    for each in (tmp_path / "0", tmp_path / "111"):
        os.utime(each, (100, 100))
    assert find_profile(tmp_path, "")[0] == tmp_path / "111"
    _used(tmp_path / "222" / "savegame" / "one.aoe2record", 7000)
    os.utime(tmp_path / "222", (100, 100))
    folder, why = find_profile(tmp_path, "")
    assert folder == tmp_path / "222"
    assert "222" in why
    assert "--profile" in why
    assert find_profile(tmp_path, "111")[0] == tmp_path / "111"
    assert find_profile(tmp_path / "elsewhere", str(tmp_path / "111"))[0] == tmp_path / "111"


@pytest.mark.parametrize("named", ["", "0", "333"])
def test_stops_without_a_folder_of_a_player(named: str, tmp_path: Path) -> None:
    tmp_path = tmp_path / "Age of Empires 2 DE"
    (tmp_path / "0").mkdir(parents=True)
    with pytest.raises(NoProfileError):
        _ = find_profile(tmp_path, named)


@pytest.mark.parametrize("named", ["Documents", "Age of Empires 2 DE/notes", "Another Game/111"])
def test_takes_a_named_folder_only_when_it_is_one_of_the_game(named: str, tmp_path: Path) -> None:
    (tmp_path / named).mkdir(parents=True)
    with pytest.raises(NoProfileError, match="not the folder"):
        _ = find_profile(tmp_path / "Age of Empires 2 DE", str(tmp_path / named))


@pytest.mark.parametrize(
    ("listing", "runs"),
    [(b'"explorer.exe","1"\r\n"AoE2DE_s.exe","2"\r\n', True), (b'"explorer.exe","1"\r\n', False), (None, None)],
)
def test_sees_the_game_among_the_programs(listing: bytes | None, runs: bool | None) -> None:
    assert game_runs(lambda: listing) is runs
