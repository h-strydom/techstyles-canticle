"""The limit of 100 is the player's alone: computer players, allies and enemies, start with 200."""

from pathlib import Path

from crucible.battle import Battle, Player
from crucible.scenario_file import write
from scenarios.library import opened


def test_you_start_with_100_and_computer_players_with_200(tmp_path: Path) -> None:
    path = tmp_path / "battle.aoe2scenario"
    write(Battle(seed=1, mark=1, players=(Player("Britons", 1), Player("Celts", 1), Player("Franks", 2))), path)
    found = opened(path).player_manager.players
    assert [found[number].population_cap for number in (1, 2, 3)] == [100, 200, 200]
