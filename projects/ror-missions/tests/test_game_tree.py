"""Reads a tree of our own. The real file belongs to the game, so no test has it."""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import cast

import pytest

from ror_missions.command import main
from ror_missions.cursor import UnreadableError
from ror_missions.game_tree import Data, tree_of


@dataclass
class Made:
    """Stands for every part of the data. Each reader takes the fields that it knows."""

    name: str = ""
    type: int = 0
    a: int = -1
    b: int = -1
    unit_id: int = -1
    location_id: int = -1
    civ: int = -1
    effect_id: int = -1
    tech_id: int = -1
    enabled: int = 0
    required_tech_count: int = 0
    required_techs: list[int] = field(default_factory=list)
    research_locations: list["Made"] = field(default_factory=list)
    effect_commands: list["Made"] = field(default_factory=list)
    train_locations: list["Made"] = field(default_factory=list)
    creatable: "Made | None" = None
    building: "Made | None" = None


@dataclass
class Civilization:
    units: list[Made | None]


@dataclass
class Game:
    techs: list[Made]
    effects: list[Made]
    civs: list[Civilization]


def _tree_of(game: Game) -> str:
    return tree_of(cast("Data", cast("object", game)))


def _made_at(*places: int) -> Made:
    return Made(train_locations=[Made(unit_id=place) for place in places])


@pytest.fixture
def game() -> Game:
    """A dock that starts technology 0, a boat that becomes a ship with technology 1, and a rock."""
    dock = Made("Dock", enabled=1, creatable=_made_at(2, -1), building=Made(tech_id=0))
    units = [dock, Made("Boat", creatable=_made_at(0)), Made("Builder", building=Made(tech_id=5)), Made("Rock"), None]
    units.append(Made("Hero that nothing switches on", creatable=_made_at(0)))
    commands = [Made(type=2, a=1, b=1), Made(type=2, a=3, b=0), Made(type=3, a=1, b=3)]
    ship = Made("Ship", effect_id=0, required_techs=[0, -1], required_tech_count=1)
    ship.research_locations = [Made(location_id=0)]
    civilizations = [Civilization([]), Civilization(units), Civilization(units)]
    return Game([Made("Dock"), ship], [Made(effect_commands=commands)], civilizations)


def test_keeps_the_technology_with_the_number_0(game: Game) -> None:
    tree = cast("object", json.loads(_tree_of(game)))
    assert tree == {
        "techs": {
            "0": {"name": "Dock"},
            "1": {"name": "Ship", "needs": [0], "count": 1, "at": [0], "enables": [1], "upgrades": [[1, 3]]},
        },
        "objects": {
            "0": {"name": "Dock", "at": 2, "on": True, "starts": 0},
            "1": {"name": "Boat", "at": 0},
            "2": {"name": "Builder", "starts": 5},
        },
    }


def test_refuses_what_the_walk_cannot_follow(game: Game) -> None:
    game.techs[1].civ = 3
    with pytest.raises(UnreadableError, match="to one civilization"):
        _ = _tree_of(game)
    game.techs[1].civ = -1
    game.civs.append(Civilization([Made("Dock", creatable=_made_at(1)), *game.civs[1].units[1:]]))
    with pytest.raises(UnreadableError, match="more than one maker"):
        _ = _tree_of(game)


def test_a_file_that_is_no_game_data_gives_one_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    wrong = tmp_path / "wrong.dat"
    _ = wrong.write_bytes(b"nothing")
    for path in (wrong, tmp_path / "missing.dat"):
        assert main(["game-tree", str(path), str(tmp_path / "tree.json")]) == 2
        assert len(capsys.readouterr().err.splitlines()) == 1
