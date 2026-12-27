"""Asks of every campaign whether what a script waits for can happen: room to train, waves, targets and ships."""

import math

import pytest
from test_opponents import ON_LAND

from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.originals import Original
from ror_missions.reach import Ground, pieces
from ror_missions.settings import SHARES, Settings, all_settings, numbers
from ror_missions.shores import WARSHIPS, camp

ALL = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
OPPONENTS = [(mission, int(number)) for mission, players in all_settings().items() for number in players]
SIEGE = frozenset({"Stone Thrower", "Catapult", "Heavy Catapult", "Ballista", "Helepolis"})
OTHERS = frozenset(
    {"Villager", "Priest", "Scout", "Light Transport", "Heavy Transport", "Fishing Boat", "Fishing Ship"}
    | {"Trade Boat", "Merchant Ship", "Juggernaught"}
)
UNITS = ON_LAND | WARSHIPS | SIEGE | OTHERS
EACH = 60  # Seconds, and more than that, for one more of a kind.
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
        trained = values["gl-first"] // EACH  # So many of a kind are there in time, over those who stand there.
        wanted = {name: min(count, standing.count(name) + trained) for name, count in wanted.items()}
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


@pytest.mark.parametrize(("mission", "number"), LANDING)
def test_those_ashore_can_walk_to_their_goal(mission: str, number: int) -> None:
    original, plan = ALL[mission], _his(mission, number).get("landing", {})
    if "beach" not in plan:
        return  # The beach is then on the land of the goal by the way it is picked.
    land = _land(original)
    assert _piece(original, land, *plan.get("goal") or camp(original)) == _piece(original, land, *plan["beach"])


# He has towns and ships at several shores, and whoever of one town boards is enough.
SEVERAL_SHORES = {("the-rise-of-rome-2", 2), ("the-first-punic-war-2", 2)}


@pytest.mark.parametrize(("mission", "number"), LANDING)
def test_whoever_is_trained_for_a_landing_can_board(mission: str, number: int) -> None:
    settings = _his(mission, number)
    plan, objects = settings.get("landing", {}), ALL[mission].players[number - 1].objects
    ships = [(each.x, each.y) for each in objects if object_name(each.kind) in {"Light Transport", "Heavy Transport"}]
    ships = ships or [(each.x, each.y) for each in objects if object_name(each.kind) == "Dock"]
    if harbour := plan.get("harbour"):
        ships = [(harbour[0], harbour[1])]  # Every ship is sent there before anybody boards.
    boarding = set(settings.get("trains", {}))
    if not plan.get("siege"):
        boarding -= TRAINS["Siege Workshop"]
    far: dict[str, list[float]] = {}
    for maker in objects:
        kind = object_name(maker.kind)
        if TRAINS.get(kind, set[str]()) & boarding:
            far.setdefault(kind, []).append(max((math.dist((maker.x, maker.y), ship) for ship in ships), default=0))
    if not ships:
        return  # Without a ship or a Dock there is nothing to measure.
    for kind, away in far.items():
        # With towns and ships at several shores, one maker of a kind beside one of the ships is enough.
        his = [(each.x, each.y) for each in objects if object_name(each.kind) == kind]
        nearest = min(math.dist(maker, ship) for maker in his for ship in ships)
        assert (nearest if (mission, number) in SEVERAL_SHORES else max(away)) <= plan.get("near", 30), kind
