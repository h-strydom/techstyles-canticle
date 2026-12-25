"""What `scenarios limits` says about a scenario, with a tree of our own."""

from pathlib import Path

import pytest

from scenarios.command import main
from scenarios.library import blank, saved
from techtree.tree import Age, Command, People, Place, Technology, Thing, Tree

CENTER, FOUNDATION, BUILDER, VILLAGER, HUT, SLINGER, THROWER = 109, 621, 118, 83, 87, 4, 7

RISING = Technology("Rising", (1,), 1, (Place(CENTER, 9),), {0: 5}, 3, does=(Command(3, VILLAGER, THROWER, -1, 0.0),))


def _tree(folder: Path) -> Path:
    built = (Place(BUILDER, 10),)
    tree = Tree(
        "invented",
        "no file",
        (Age("First Age", 1), Age("Second Age", 2)),
        CENTER,
        FOUNDATION,
        BUILDER,
        (VILLAGER,),
        {
            CENTER: Thing("Center", "buildings"),
            FOUNDATION: Thing("Center", "buildings", places=built, on=True),
            BUILDER: Thing("Builder"),
            VILLAGER: Thing("Villager", places=(Place(CENTER, 10),), on=True),
            HUT: Thing("Hut", "buildings", places=built, on=True),
            SLINGER: Thing("Slinger", places=(Place(HUT, 5),), on=True),
            THROWER: Thing("Thrower", places=(Place(HUT, 5),), on=True),
        },
        {1: Technology("First Age"), 2: Technology("Second Age", (1,), 1, (Place(CENTER, 9),), {0: 5}), 3: RISING},
        {"Britons": People(1, inside="BRITON-CIV"), "Goths": People(3, inside="GOTH-CIV")},
    )
    path = folder / "tree.json"
    tree.save(path)
    return path


def _scenario(folder: Path, civilization: str, *, hut: bool = False, age: int = 2) -> Path:
    scenario = blank()
    scenario.map_manager.map_size = 10
    player = scenario.player_manager.players[1]
    player.civilization = civilization
    player.starting_age = age
    player.disabled_units = [SLINGER, THROWER]
    player.disabled_buildings = [HUT] if hut else []
    path = folder / "scenario.aoe2scenario"
    saved(scenario, path)
    return path


def test_twigs_in_a_scenario_are_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["limits", str(_scenario(tmp_path, "BRITONS")), str(_tree(tmp_path))]) == 1
    assert "Player 1, REFUSED: Slinger and Thrower are off one by one" in capsys.readouterr().out


@pytest.mark.parametrize("age", [2, 3, 6])
def test_the_building_is_enough(tmp_path: Path, capsys: pytest.CaptureFixture[str], age: int) -> None:
    assert main(["limits", str(_scenario(tmp_path, "BRITONS", hut=True, age=age)), str(_tree(tmp_path))]) == 0
    assert "Player 1, note: Slinger changes nothing: it falls with the Hut." in capsys.readouterr().out


def test_a_random_civilization_can_be_each_one(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["limits", str(_scenario(tmp_path, "RANDOM", hut=True)), str(_tree(tmp_path))]) == 1
    said = capsys.readouterr().out
    assert "REFUSED: If the random civilization is one of Goths: He can still have Thrower: from Rising" in said
    assert "note: Slinger changes nothing" in said
    assert "Not looked at: what allies give him" in said


def test_a_civilization_that_the_tree_lacks(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["limits", str(_scenario(tmp_path, "FRANKS")), str(_tree(tmp_path))]) == 2
    assert "no civilization FRANKISH-CIV" in capsys.readouterr().err


def test_a_missing_tree(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["limits", str(_scenario(tmp_path, "BRITONS")), str(tmp_path / "none.json")]) == 2
    assert "techtree make" in capsys.readouterr().err
