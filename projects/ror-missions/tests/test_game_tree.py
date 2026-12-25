"""Reads a tree of our own. The real file belongs to the game, so no test has it."""

import json
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest

from ror_missions.command import main
from ror_missions.cursor import UnreadableError
from ror_missions.game_tree import text_of
from techtree.tree import Change, Command, People, Place, Technology, Thing, Tree


@pytest.fixture
def game() -> Tree:
    """A dock that starts technology 0, a boat that becomes a ship with technology 1, and a rock."""
    commands = (Command(2, 1, 1, -1, 0.0), Command(2, 3, 0, -1, 0.0), Command(3, 1, 3, -1, 0.0))
    return Tree(
        game="invented",
        source="",
        ages=(),
        center=0,
        foundation=0,
        builder=2,
        villagers=(),
        things={
            0: Thing("", places=(Place(2, 9), Place(-1, 9)), on=True, starts=0, inside="Dock"),
            1: Thing("", places=(Place(0, 9),), inside="Boat"),
            2: Thing("", starts=5, inside="Builder"),
            3: Thing("", inside="Rock"),
            5: Thing("", places=(Place(0, 9),), inside="Hero that nothing switches on"),
        },
        technologies={
            0: Technology("", inside="Dock"),
            1: Technology("", (0,), 1, (Place(0, 9),), does=commands, inside="Ship"),
        },
        peoples={"one": People(1), "two": People(2)},
    )


def test_keeps_the_technology_with_the_number_0(game: Tree) -> None:
    tree = cast("object", json.loads(text_of(game)))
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


def test_refuses_what_the_walk_cannot_follow(game: Tree) -> None:
    ship = replace(game.technologies[1], people=3)
    with pytest.raises(UnreadableError, match="to one civilization"):
        _ = text_of(replace(game, technologies={**game.technologies, 1: ship}))
    other = People(3, changes={0: Change(on=True, places=(Place(1, 9),))})
    with pytest.raises(UnreadableError, match="more than one maker"):
        _ = text_of(replace(game, peoples={**game.peoples, "three": other}))


def test_a_file_that_is_no_game_data_gives_one_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    wrong = tmp_path / "wrong.dat"
    _ = wrong.write_bytes(b"nothing")
    for path in (wrong, tmp_path / "missing.dat"):
        assert main(["game-tree", str(path), str(tmp_path / "tree.json")]) == 2
        assert len(capsys.readouterr().err.splitlines()) == 1
