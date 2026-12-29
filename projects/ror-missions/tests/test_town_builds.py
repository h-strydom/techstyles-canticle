"""What a town is told to build, it can build: the building is open to it with what it researches."""

import pytest
from mission_reading import MISSIONS
from test_trainable import taker

from ror_missions.army_defaults import with_army
from ror_missions.kept import load
from ror_missions.limits import later_forms, trainable
from ror_missions.names import object_name
from ror_missions.settings import RESEARCHES, all_settings, rome_id

# What the town part of every script builds by itself.
ALWAYS = ("House", "Storage Pit", "Granary", "Farm")


def _wanted() -> list[tuple[str, int, str]]:
    """Name each building of which a town is to have more than stand at the start."""
    found = list[tuple[str, int, str]]()
    for mission, players in all_settings().items():
        for number, his in players.items():
            if "town" not in his:
                continue
            player = load(MISSIONS[mission]).players[int(number) - 1]
            builds = dict(his.get("town", {}).get("builds", {}))
            for step in with_army(his, player).get("army", []):
                builds |= step.get("builds", {})
            standing = [object_name(thing.kind) for thing in player.objects]
            found += [(mission, int(number), name) for name, count in builds.items() if count > standing.count(name)]
    return found


@pytest.mark.parametrize(("mission", "number", "building"), _wanted())
def test_the_town_can_build_it(mission: str, number: int, building: str) -> None:
    """The Etruscans were told to build six Watch Towers, and nobody researched Watch Tower."""
    player = load(MISSIONS[mission]).players[number - 1]
    his = with_army(all_settings()[mission][str(number)], player)
    town = his.get("town", {})
    builds = {*town.get("builds", {}), *ALWAYS}
    asked = [*his.get("researches", []), *town.get("ages", {})]
    for step in his.get("army", []):
        builds |= set(step.get("builds", {}))
        asked += step.get("researches", [])
    kind = rome_id(building)
    standing = [rome_id(name) for thing in player.objects if (name := object_name(thing.kind)) != building]
    can = trainable(
        taker(mission, number),
        standing,
        [rome_id(name) for name in builds],
        [RESEARCHES[name] for name in asked],
    )
    assert {kind, *later_forms(kind)} & can
