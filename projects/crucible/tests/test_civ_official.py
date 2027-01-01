"""The comparison with the data of a game, on a small invented tree."""

from collections.abc import Mapping
from pathlib import Path

import pytest

from crucible.civs import __main__ as command
from crucible.civs.load import Catalogue, effect
from crucible.civs.model import Effect, Group, Piece
from crucible.civs.official import MISSING, SAME, UNREAD, VALUE, WIDER, compare, names_not_in
from crucible.civs.unsaid import UNSAID
from techtree.tree import BUILDING, Age, Command, People, Place, Technology, Thing, Tree

KNIGHT, ARCHER, FARMER, STABLE, CHIVALRY, LOOM = 38, 4, 590, 101, 500, 22


def tree() -> Tree:
    made = (Place(STABLE, 10),)
    things = {
        KNIGHT: Thing("Knight", kind=12, places=made, cost={0: 60, 3: 75}, on=True),
        ARCHER: Thing("Archer", kind=0, places=made, cost={0: 20, 1: 25}, on=True),
        FARMER: Thing("Farmer", kind=4),
        STABLE: Thing("Stable", group=BUILDING, kind=3, places=(Place(FARMER, 10),), cost={1: 175}, on=True),
    }
    bonus = (
        Command(5, KNIGHT, -1, 0, 1.2),  # hit points
        Command(5, ARCHER, -1, 0, 1.2),
        Command(4, KNIGHT, -1, 9, 15 * 256 + 2),  # attack against archers
        Command(5, KNIGHT, -1, 103, 0.5),  # food cost
        Command(5, ARCHER, -1, 103, 0.5),  # and of a thing that the piece does not name
        Command(0, KNIGHT, -1, 110, -0.9),  # the population that it takes, set
        Command(0, KNIGHT, -1, 24, 0.25),  # resistance to bonus damage, set
        Command(0, KNIGHT, -1, 63, 1),  # attacks pass through armor
        Command(0, ARCHER, -1, 5, 2),  # a speed, set
        Command(1, 85, 0, -1, 0.9),  # the price of every technology
        Command(1, 89, 0, -1, 2),  # how fast Monks heal
        Command(0, STABLE, -1, 27, 55),  # food when it is built
        Command(6, 47, 0, -1, 1.15),  # how long gold lasts
        Command(1, 241, 0, -1, 33),  # gold beside the stone
        Command(1, 273, 1, -1, -0.15),  # damage from below
        Command(1, 92, 1, -1, -50),  # the wood at the start
        Command(101, LOOM, 0, 0, 0),  # Loom costs no food
        Command(103, LOOM, 0, 0, 5),
    )
    technologies = {
        CHIVALRY: Technology(
            "Chivalry", places=(Place(STABLE, 40),), people=1, does=(Command(5, STABLE, -1, 13, 1.4),)
        ),
        LOOM: Technology("Loom", places=(Place(STABLE, 25),), cost={0: 50}),
        104: Technology("Dark Age"),
        1: Technology("", people=1, does=bonus),
    }
    peoples = {"Franks": People(1, team=(Command(15, KNIGHT, -1, 1, 2),))}
    ages = (Age("Dark Age", 104),)
    return Tree("aoe2-de", "", ages, STABLE, STABLE, FARMER, (FARMER,), things, technologies, peoples)


def catalogue(*effects: Mapping[str, object], slot: str = "bonus", technology: str = "") -> Catalogue:
    read: tuple[Effect, ...] = tuple(effect(each) for each in effects)
    piece = Piece("Franks", "one", slot, {"normal": read}, technology=technology)
    things = {"Knight": (KNIGHT,), "Archer": (ARCHER,), "Farmer": (FARMER,), "Stable": (STABLE,), "Gone": (999,)}
    groups = {
        "all": Group(("All",), every="unit"),
        "cloth": Group(("Cloth",), technologies=("Loom",)),
        "monks": Group(("Monks",), things=("Knight",)),
    }
    return Catalogue({piece.key: piece}, groups, things, {"Loom": (LOOM,), "Lost": (998,)}, {})


def found(*effects: Mapping[str, object], slot: str = "bonus", technology: str = "") -> list[str]:
    compared = compare(tree(), catalogue(*effects, slot=slot, technology=technology))
    return [each.what for each in compared if each.what != UNSAID]


def times(stat: str, value: float, *on: str) -> dict[str, object]:
    return {"do": "times", "stat": stat, "on": list(on), "value": value}


@pytest.mark.parametrize(
    ("raw", "what"),
    [
        (times("hit_points", 1.2, "Knight"), [SAME, WIDER]),
        (times("hit_points", 1.2, "@all"), [SAME]),
        (times("hit_points", 1.5, "Knight"), [VALUE]),
        (times("speed", 1.5, "Knight"), [MISSING]),
        (times("speed", 1.5, "Gone"), [UNREAD]),
        ({"do": "add", "stat": "attack", "class": "archers", "on": ["Knight"], "value": 2}, [SAME]),
        ({"do": "add", "stat": "attack", "class": "archers", "on": ["Knight"], "value": 3}, [VALUE]),
        (times("food_cost", 0.5, "Knight"), [SAME, WIDER]),
        (times("population", 0.9, "Knight"), [SAME]),
        (times("population", 0.5, "Knight"), [VALUE]),
        ({"do": "add", "stat": "bonus_damage_resistance", "on": ["Knight"], "value": 0.25}, [SAME]),
        (times("speed", 2, "Archer"), [UNREAD]),
        ({"do": "ignore_armour", "on": ["Knight"], "value": 1}, [SAME]),
        ({"do": "ignore_armour", "on": ["Archer"], "value": 1}, [MISSING]),
        ({"do": "trample", "on": ["Gone"]}, [UNREAD]),
        ({"do": "techs_cost_all", "sets": 0.9}, [SAME]),
        ({"do": "techs_cost_all", "sets": 0.8}, [VALUE]),
        ({"do": "high_ground_resist", "value": 0.15}, [SAME]),
        ({"do": "extra_town_centers", "value": 1}, [MISSING]),
        (times("work_rate", 2, "@monks"), [SAME]),
        ({"do": "build_bonus", "on": ["Stable"], "resources": ["food"], "value": 55}, [SAME]),
        ({"do": "lasts_longer", "resources": ["gold"], "value": 1.15}, [SAME]),
        ({"do": "also_gathers", "on": ["Stone Miner"], "resources": ["gold"], "value": 1}, [SAME]),
        ({"do": "also_gathers", "on": ["Stone Miner"], "resources": ["wood"], "value": 1}, [UNREAD]),
        (times("food_cost", 0.8, "Knight"), [VALUE]),
        (times("food_cost", 0.8, "Stable"), [UNREAD]),
        ({"do": "give", "stat": "wood", "value": -50}, [SAME]),
        ({"do": "give", "stat": "wood", "value": -70}, [VALUE]),
        ({"do": "give", "stat": "gold", "value": 70}, [MISSING]),
        ({"do": "techs_cost", "technologies": ["@cloth"], "value": 0}, [SAME]),
        ({"do": "techs_cost", "technologies": ["Loom"], "value": 0.5}, [VALUE]),
        ({"do": "techs_time", "technologies": ["Loom"], "value": 0.2}, [SAME]),
        ({"do": "techs_cost", "technologies": ["Lost"], "value": 0}, [UNREAD]),
        ({"do": "train", "on": ["Knight"]}, [SAME]),
        ({"do": "train", "on": ["Gone"]}, [MISSING]),
        ({"do": "loot"}, [UNREAD]),
    ],
)
def test_one_effect_against_the_data(raw: Mapping[str, object], what: list[str]) -> None:
    assert found(raw) == what


def test_team_and_unique_technology_have_commands_of_their_own() -> None:
    sight = {"do": "add", "stat": "line_of_sight", "on": ["Knight"], "value": 2}
    assert found(sight, slot="team") == [MISSING]
    assert found(times("work_rate", 1.4, "Stable"), slot="technology", technology="Chivalry") == [SAME]
    assert found(times("work_rate", 1.4, "Stable"), slot="technology", technology="Nothing") == [MISSING]


def test_names_that_the_tree_does_not_have() -> None:
    assert names_not_in(tree(), catalogue()) == ["Lost", "Gone"]


def test_the_command_lists_what_differs(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    path = tmp_path / "tree.json"
    tree().save(path)
    monkeypatch.setattr(command, "load", lambda: catalogue(times("hit_points", 1.5, "Knight")))
    assert command.main(["compare", "--tree", str(path)]) == 0
    assert "franks/one: other value" in capsys.readouterr().out
    assert command.main(["cards", "franks"]) == 0
    assert "franks/one normal: +50% hit points: Knight" in capsys.readouterr().out
    assert command.main(["ways"]) == 0
    assert "SCRIPT 1" in capsys.readouterr().out
