"""Asks of every campaign whether what a script waits for can happen: room to train, waves, targets and ships."""

import pytest
from test_opponents import ON_LAND

from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.originals import Object, Original
from ror_missions.reach import Ground, pieces
from ror_missions.settings import SHARES, Settings, all_settings, numbers
from ror_missions.shores import WARSHIPS, camp
from ror_missions.waves import leader

ALL = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
OPPONENTS = [(mission, int(number)) for mission, players in all_settings().items() for number in players]
SIEGE = frozenset({"Stone Thrower", "Catapult", "Heavy Catapult", "Ballista", "Helepolis"})
OTHERS = frozenset(
    {"Villager", "Priest", "Scout", "Light Transport", "Heavy Transport", "Fishing Boat", "Fishing Ship"}
    | {"Trade Boat", "Merchant Ship", "Juggernaught"}
)
UNITS = ON_LAND | WARSHIPS | SIEGE | OTHERS
EARLY = 240  # Seconds. Before this hardly anybody is trained, so a first wave is made of those who stand there.
TRAINS = {
    "Barracks": {"Clubman", "Short Swordsman", "Broad Swordsman", "Long Swordsman", "Slinger"},
    "Archery Range": {"Bowman", "Improved Bowman"},
    "Stable": {"Cavalry", "War Elephant"},
    "Siege Workshop": {"Stone Thrower"},
}


def _his(mission: str, number: int) -> Settings:
    return all_settings()[mission][str(number)]


def _names(mission: str, number: int) -> list[str]:
    return [object_name(thing.kind) for thing in ALL[mission].players[number - 1].objects]


ATTACKERS = [
    (mission, number)
    for mission, number in OPPONENTS
    if "size" in _his(mission, number).get("attack", {})
    and _his(mission, number).get("attack", {}).get("how") != "skirmish"
]
LANDING = [(mission, number) for mission, number in OPPONENTS if "landing" in _his(mission, number)]


@pytest.mark.parametrize("name", ALL)
def test_nobody_starts_at_his_population_limit(name: str) -> None:
    """Whoever does, trains nobody, and his dead builders stay dead."""
    for player in switched_on().on_top_of(ALL[name], name).players:
        units = sum(object_name(thing.kind) in UNITS for thing in player.objects)
        assert units < player.population, player.name


@pytest.mark.parametrize(("mission", "number"), ATTACKERS)
def test_the_first_wave_can_reach_its_size(mission: str, number: int) -> None:
    settings = _his(mission, number)
    attack, standing = settings.get("attack", {}), _names(mission, number)
    ships = attack.get("how") == "ships"
    leaves = WARSHIPS if ships else ON_LAND | ({"Scout"} if attack.get("takes_scouts") else set[str]())
    for level in SHARES:
        values = numbers(level, settings)
        wanted = {
            name: values[f"gl-wanted-{place}"]
            for place, name in enumerate(settings.get("trains", {}), start=1)
            if name in leaves
        }
        if values["gl-first"] < EARLY:
            wanted = {}
        can = sum(max(standing.count(name), wanted.get(name, 0)) for name in leaves)
        can += min(sum(name in SIEGE for name in standing), values["gl-siege"])
        can -= 0 if ships else settings.get("guards", 0)
        assert values["gl-wave-size"] <= can, level


def _land(original: Original) -> list[int]:
    """Give the pieces of land. Walls and buildings of players do not part them, because soldiers break them."""
    ground = Ground("original", original.width, original.terrain, [(e.kind, e.x, e.y) for e in original.neutral])
    return pieces(ground, "foot")


def _piece(original: Original, land: list[int], x: float, y: float) -> int:
    """Give the piece of the open tile nearest to a place."""
    width = original.width
    place = min(
        (place for place, piece in enumerate(land) if piece >= 0),
        key=lambda place: (place % width - x) ** 2 + (place // width - y) ** 2,
    )
    return land[place]


@pytest.mark.parametrize(("mission", "number"), ATTACKERS)
def test_a_wave_by_land_can_walk_to_its_goal(mission: str, number: int) -> None:
    original, attack = ALL[mission], _his(mission, number).get("attack", {})
    if attack.get("how") == "ships":
        return
    player = original.players[number - 1]
    soldiers = [thing for thing in player.objects if object_name(thing.kind) in ON_LAND | {"Villager"}]
    if not soldiers:
        return
    land = _land(original)
    x, y = leader(original, player, mission).goal
    assert _piece(original, land, x, y) in {_piece(original, land, each.x, each.y) for each in soldiers}


@pytest.mark.parametrize(("mission", "number"), LANDING)
def test_those_ashore_can_walk_to_their_goal(mission: str, number: int) -> None:
    original, plan = ALL[mission], _his(mission, number).get("landing", {})
    if "beach" not in plan:
        return  # The beach is then on the land of the goal by the way it is picked.
    land = _land(original)
    assert _piece(original, land, *plan.get("goal") or camp(original)) == _piece(original, land, *plan["beach"])


def _far(one: Object, other: Object) -> float:
    return ((one.x - other.x) ** 2 + (one.y - other.y) ** 2) ** 0.5


# Their builder is changing how these board.
OPEN = {("the-rise-of-rome-2", 2), ("the-first-punic-war-2", 2)}
BOARDING = [
    pytest.param(*each, marks=pytest.mark.xfail(reason="open in Rome and Punic")) if each in OPEN else each
    for each in LANDING
]


@pytest.mark.parametrize(("mission", "number"), BOARDING)
def test_whoever_is_trained_for_a_landing_can_board(mission: str, number: int) -> None:
    settings = _his(mission, number)
    plan, objects = settings.get("landing", {}), ALL[mission].players[number - 1].objects
    ships = [each for each in objects if object_name(each.kind) in {"Light Transport", "Heavy Transport"}]
    ships = ships or [each for each in objects if object_name(each.kind) == "Dock"]
    boarding = set(settings.get("trains", {}))
    if not plan.get("siege"):
        boarding -= TRAINS["Siege Workshop"]
    for maker in objects:
        if TRAINS.get(object_name(maker.kind), set[str]()) & boarding:
            assert all(_far(maker, ship) <= plan.get("near", 30) for ship in ships), object_name(maker.kind)
