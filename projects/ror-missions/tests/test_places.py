"""Finds the game among made-up folders."""

from pathlib import Path

import pytest

from ror_missions.cursor import UnreadableError
from ror_missions.game_folder import NEEDED, find_game, steam_games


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
