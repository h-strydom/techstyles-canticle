"""A test of its own: waves of our script against a town behind a closed wall with towers, to be watched in the game.

The town has no gate. The attacker is made like the opponent of a mission, so what his waves do here they do there.
"""

from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path

from ror_missions.conversion import civilization, new_object
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.opponents import script_of
from ror_missions.originals import Object, Original, Player
from ror_missions.our_scripts import script
from ror_missions.settings import Attack, Settings
from scenarios.library import Scenario, saved
from scenarios.rome import Seat, Spot, for_rome, place

SIZE = 120
# The wall is a square. The attacker stands west of it.
WEST, EAST, NORTH, SOUTH = 70, 100, 45, 75
# The kinds of the original.
TOWN_CENTER, HOUSE, VILLAGER, WALL, TOWER, CLUBMAN = 109, 70, 83, 72, 79, 73
BARRACKS, RANGE, SIEGE_WORKSHOP, STORAGE_PIT, GRANARY, ACADEMY = 12, 87, 49, 103, 68, 0
# Without siege weapons and with Hoplites and Bowmen, the wave breaks the wall by hand (#4335).
VARIANTS = ("plain", "siege", "defenders", "hoplites", "gap", "beside")
GAP = range(WEST + 4, WEST + 7)  # Tiles of the north side that are open in `gap`, beside the corner that waves reach.
# What a wave hits with the way open, beside pieces that it could turn to: a tower in the line at the edge of the gap,
# and a House outside the west wall, on the side that the waves come from.
IN_LINE, OUTSIDE = (GAP.start - 1, NORTH), (WEST - 3, NORTH + 2)


def _wall() -> Iterator[tuple[int, int]]:
    for x in range(WEST, EAST + 1):
        yield from ((x, NORTH), (x, SOUTH))
    for y in range(NORTH + 1, SOUTH):
        yield from ((WEST, y), (EAST, y))


def _towers() -> Iterator[tuple[int, int]]:
    """Give a place two tiles behind the wall for every sixth tile of it, more of them on the side of the attacker."""
    for y in range(NORTH + 4, SOUTH - 2, 4):
        yield (WEST + 2, y)
    for x in range(WEST + 8, EAST - 3, 8):
        yield from ((x, NORTH + 2), (x, SOUTH - 2))
    for y in range(NORTH + 8, SOUTH - 7, 8):
        yield (EAST - 2, y)


def _town(defenders: bool, *, gap: bool, beside: bool) -> Iterator[tuple[int, int, int]]:
    yield TOWN_CENTER, 87, 60
    yield from ((HOUSE, x, y) for x in (78, 82, 92) for y in (50, 70))
    yield from ((VILLAGER, x, y) for x in range(82, 92, 2) for y in (54, 56, 65, 67))
    taken: set[tuple[int, int]] = {IN_LINE} if beside else set()
    yield from ((WALL, x, y) for x, y in _wall() if not (gap and y == NORTH and x in GAP) and (x, y) not in taken)
    if beside:
        yield TOWER, *IN_LINE
        yield HOUSE, *OUTSIDE
    yield from ((TOWER, x, y) for x, y in _towers())
    # Without them nobody of the town stands within 7 tiles of the wall, where a wave fights who is nearest.
    if defenders:
        yield from ((CLUBMAN, WEST + 4, y) for y in range(56, 65, 2))


def _camp(siege: bool, *, hoplites: bool) -> Iterator[tuple[int, int, int]]:
    yield TOWN_CENTER, 24, 60
    yield BARRACKS, 30, 52
    yield RANGE, 30, 68
    yield STORAGE_PIT, 18, 52
    yield GRANARY, 18, 68
    yield from ((HOUSE, x, y) for x in (10, 14) for y in range(46, 76, 4))
    yield from ((VILLAGER, 20, y) for y in range(56, 66))
    yield from ((CLUBMAN, 36, y) for y in range(54, 66))
    if siege:
        yield SIEGE_WORKSHOP, 30, 60
    if hoplites:
        yield ACADEMY, 24, 70


def _his(siege: bool, *, hoplites: bool) -> Settings:
    attack: Attack = {"first": 3, "pause": 4, "size": [6, 12], "grows": 2, "at": ["villagers", "buildings"]}
    if siege:
        attack["siege"] = 2
    throwers = {"Stone Thrower": 3} if siege else {}
    return {
        "town": {"villagers": 10, "gather": [50, 30, 20, 0], "builds": {}, "ages": {}},
        "trains": {"Hoplite": 8, "Bowman": 8} if hoplites else {"Clubman": 14, **throwers},
        "attack": attack,
    }


def _objects(things: Iterator[tuple[int, int, int]], first: int) -> tuple[Object, ...]:
    return tuple(Object(number, kind, x + 0.5, y + 0.5) for number, (kind, x, y) in enumerate(things, start=first))


def made(variant: str) -> tuple[Original, Settings]:
    """Give the map of a variant as a mission of the original would be read, and what the attacker does."""
    siege, defenders = variant == "siege", variant == "defenders"
    beside = variant == "beside"
    hoplites, gap = beside or variant in {"hoplites", "gap"}, beside or variant == "gap"
    base = load(all_missions(KEPT)[0])  # For what a test of its own does not care about.
    one = replace(base.players[0], switched_off=(), switched_off_unknown=(), conditions=(), population=200)
    things = _objects(_town(defenders, gap=gap, beside=beside), 1)
    town = replace(one, number=1, name="Town", human=True, age="Tool Age", objects=things)
    age = "Bronze Age" if siege or hoplites else "Tool Age"
    foe: Player = replace(
        one,
        number=2,
        name="Attacker",
        human=False,
        age=age,
        food=6000,
        wood=4000,
        gold=1000,
        stone=200,
        objects=_objects(_camp(siege, hoplites=hoplites), 1000),
        switched_off=() if siege else ("Siege Workshop",),  # Or he would get siege weapons at the wall (siege.py).
    )
    original = replace(
        base,
        width=SIZE,
        height=SIZE,
        terrain=bytes(SIZE * SIZE),
        heights=bytes(SIZE * SIZE),
        players=(town, foe),
        neutral=(),
        ownerless=(),
    )
    return original, _his(siege, hoplites=hoplites)


def built(variant: str) -> Scenario:
    original, his = made(variant)
    town, foe = original.players
    # The report is of this test alone: no mission says anything.
    said = script("general/breach-report")
    text = f"{script_of(original, 'walled-town', foe.number, his)}\n{said}"
    ages = {"Tool Age": 1, "Bronze Age": 2}
    seats = [
        Seat("Town", civilization(town.civilization), human=True, age=ages[town.age], food=500, wood=500),
        Seat(
            "Attacker",
            civilization(foe.civilization),
            script=text,
            age=ages[foe.age],
            food=foe.food,
            wood=foe.wood,
            gold=foe.gold,
            stone=foe.stone,
        ),
    ]
    scenario = for_rome(SIZE, seats)
    for player in original.players:
        for each in player.objects:
            _ = place(scenario, player.number, new_object(each.kind), Spot(each.x, each.y))
    return scenario


def save(folder: Path) -> list[Path]:
    """Save one scenario for each variant. It never writes over a file.

    Raises:
        FileExistsError: a file is there already.
    """
    found = list[Path]()
    for variant in VARIANTS:
        target = folder / f"canticle-walled-town-{variant}.aoe2scenario"
        if target.exists():
            raise FileExistsError(f"{target} exists already. Remove it, or name another folder.")
        folder.mkdir(parents=True, exist_ok=True)
        saved(built(variant), target)
        found.append(target)
    return found
