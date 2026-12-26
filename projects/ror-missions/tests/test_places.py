"""Finds the game and the user's folder among made-up folders."""

import os
from pathlib import Path

import pytest

from ror_missions.cursor import UnreadableError
from ror_missions.game_folder import NEEDED, find_game, steam_games
from ror_missions.profile_folder import find_profile
from ror_missions.running import game_runs


def _game(folder: Path) -> Path:
    for needed in NEEDED:
        (folder / needed).parent.mkdir(parents=True, exist_ok=True)
        _ = (folder / needed).write_bytes(b"")
    return folder


def _steam(tmp_path: Path) -> tuple[Path, Path]:
    """A Steam whose game stands in its second library, written as Steam writes a path of Windows."""
    steam, library = tmp_path / "steam", tmp_path / "other library"
    (steam / "steamapps").mkdir(parents=True)
    escaped = str(library).replace("\\", "\\\\")
    _ = (steam / "steamapps" / "libraryfolders.vdf").write_text(
        f'"libraryfolders"\n{{\n "1"\n {{\n  "path"\t\t"{escaped}"\n }}\n}}\n', encoding="utf-8"
    )
    (library / "steamapps").mkdir(parents=True)
    _ = (library / "steamapps" / "appmanifest_813780.acf").write_text(
        '"AppState"\n{\n "installdir"\t\t"Its Folder"\n}\n', encoding="utf-8"
    )
    return steam, _game(library / "steamapps" / "common" / "Its Folder")


def test_finds_the_game_in_any_library(tmp_path: Path) -> None:
    steam, game = _steam(tmp_path)
    assert steam_games([steam, tmp_path / "no steam", steam]) == [game]


def test_takes_the_named_folder_or_the_first_that_has_the_game(tmp_path: Path) -> None:
    game, empty = _game(tmp_path / "game"), tmp_path / "empty"
    assert find_game(None, lambda: [empty, game]) == game
    assert find_game(game, lambda: []) == game
    with pytest.raises(UnreadableError, match="--game"):
        _ = find_game(None, lambda: [empty])
    with pytest.raises(UnreadableError, match="empty"):
        _ = find_game(empty, lambda: [game])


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
    with pytest.raises(UnreadableError):
        _ = find_profile(tmp_path, named)


@pytest.mark.parametrize("named", ["Documents", "Age of Empires 2 DE/notes", "Another Game/111"])
def test_takes_a_named_folder_only_when_it_is_one_of_the_game(named: str, tmp_path: Path) -> None:
    (tmp_path / named).mkdir(parents=True)
    with pytest.raises(UnreadableError, match="not the folder"):
        _ = find_profile(tmp_path / "Age of Empires 2 DE", str(tmp_path / named))


@pytest.mark.parametrize(
    ("listing", "runs"),
    [(b'"explorer.exe","1"\r\n"AoE2DE_s.exe","2"\r\n', True), (b'"explorer.exe","1"\r\n', False), (None, None)],
)
def test_sees_the_game_among_the_programs(listing: bytes | None, runs: bool | None) -> None:
    assert game_runs(lambda: listing) is runs
