"""What the table does when it is pressed twice, and who goes into battle."""

from pathlib import Path

import pytest
from test_screen import saved, table
from test_session import game_writes, mark_in, player_folder

from crucible.civs.load import load
from crucible.melee import save_file
from crucible.melee.save import Save
from crucible.mixing.model import Mixing
from crucible.screen import choose
from crucible.screen.civs import Civs
from crucible.session import SCENARIO


def owning(folder: Path, *unlocked: str) -> None:
    """Put a save there that has these civilizations besides the first."""
    save_file.write(Save(mixing=Mixing(unlocked=unlocked)), folder / "save.json")


def test_play_pressed_again_while_the_game_loads_writes_nothing(tmp_path: Path) -> None:
    profile = player_folder(tmp_path / "player")
    melee = table(tmp_path, profile.folder)
    _ = melee.screen()
    first = melee.play()
    mark, written = mark_in(profile), profile.scenario(SCENARIO).stat().st_mtime_ns
    assert melee.play() == first
    assert (mark_in(profile), profile.scenario(SCENARIO).stat().st_mtime_ns) == (mark, written)
    game_writes(profile, mark, 0, 0, 1, 600, 0, 1)
    assert melee.match().state == "won"


def test_another_civilization_of_yours_goes_into_battle_with_roll_and_pay_as_they_were(tmp_path: Path) -> None:
    owning(tmp_path, "Goths")
    melee = table(tmp_path, player_folder(tmp_path / "player").folder)
    before = melee.screen()
    assert before.own.change
    after = melee.play_as("Goths")
    assert (after.own.name, after.board) == ("Goths", before.board)
    assert after.own.unit
    assert after.own.unit != before.own.unit
    assert melee.play().state == "waiting"
    taken = saved(tmp_path).playing_as
    assert taken
    assert taken.civ == "Goths"
    # The one that was played before is still yours, and Your Civs opens on the one that plays.
    civs = Civs(melee)
    _ = civs.choose("Britons")
    assert civs.your_civs().civ == "Goths"
    with pytest.raises(ValueError, match="battle"):
        _ = melee.play_as("Britons")


def test_a_civilization_that_is_not_yours_cannot_be_played(tmp_path: Path) -> None:
    melee = table(tmp_path)
    assert not melee.screen().own.change
    with pytest.raises(ValueError, match="Franks"):
        _ = melee.play_as("Franks")


def test_every_civilization_has_a_unit_to_name() -> None:
    units = {piece.civ for piece in load().pieces.values() if piece.slot == "unit"}
    assert set(choose.civs()) <= units


def test_nothing_is_said_of_runs_that_have_no_page(tmp_path: Path) -> None:
    profile = player_folder(tmp_path / "player")
    melee = table(tmp_path, profile.folder)
    for _ in range(3):
        assert melee.screen().wins is None
        _ = melee.play()
        game_writes(profile, mark_in(profile), 0, 0, 1, 600, 0, 1)
        assert melee.match().wins is None
        _ = melee.seen()
    assert saved(tmp_path).runs == 1  # kept for the day that there is a page
