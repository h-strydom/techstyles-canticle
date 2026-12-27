"""Every unit that an opponent is told to train, he can train with what he has or is told to get."""

import json
from importlib.resources import files
from typing import cast

import pytest

from ror_missions.camps import BUILDINGS
from ror_missions.conversion import civilization, switched
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.limits import trainable
from ror_missions.names import object_name
from ror_missions.opponents import RESEARCHES
from ror_missions.originals import AGES
from ror_missions.settings import all_settings, rome_id
from ror_missions.written import Taker

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
OPPONENTS = [
    (mission, int(number))
    for mission, players in sorted(all_settings().items())
    for number, his in players.items()
    if "trains" in his
]
ANY_TOWN = ("House", "Storage Pit", "Granary", "Farm")  # The general town script builds these.


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_he_can_train_what_he_is_told_to(mission: str, number: int) -> None:
    player, his = load(MISSIONS[mission]).players[number - 1], all_settings()[mission][str(number)]
    town = his.get("town", {})
    builds = [rome_id(name) for name in (*town.get("builds", {}), *(ANY_TOWN if "town" in his else ()))]
    asked = [*his.get("researches", []), *town.get("ages", {})]
    taker = Taker(
        name=player.name,
        human=False,
        civilization=civilization(player.civilization),
        buildings_of=civilization(player.civilization),
        age=AGES.index(player.age),
        stock=(0, 0, 0, 0),
        population=player.population,
        stances=(),
        without_units=(),
        without_buildings=switched(player.switched_off, "buildings"),
        without_technologies=switched(player.switched_off, "technologies"),
    )
    standing = [rome_id(name) for name in _standing(mission, number)]
    can = trainable(taker, standing, builds, [RESEARCHES[name] for name in asked])
    lacking = {name for name in his.get("trains", {}) if rome_id(name) not in can}
    assert not lacking


def test_the_data_say_which_technologies_come_by_themselves() -> None:
    """No cost, no time and no button: nobody could click them. A script's Chariot Archers came so in the game."""
    text = files("ror_missions").joinpath("tree.json").read_text(encoding="utf-8")
    techs = cast("dict[str, dict[str, object]]", json.loads(text)["techs"])
    itself = {int(number) for number, each in techs.items() if each.get("itself")}
    assert {1, 3, 59, 60, 68, 69, 70} <= itself  # Transport, Scout Ship, Chariot Archer and their like.
    assert (
        not {5, 7, 28, 57, 61, 65} & itself
    )  # War Galley, Trireme, Wheel, and the free Elephant Archer with a button.


def _standing(mission: str, number: int) -> set[str]:
    player = load(MISSIONS[mission]).players[number - 1]
    named = {object_name(thing.kind) for thing in player.objects}
    return {name for name in named if name in BUILDINGS or name == "Villager"}
