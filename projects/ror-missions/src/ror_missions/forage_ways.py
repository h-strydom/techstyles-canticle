"""A test of its own: several ways of sending villagers to food far away, side by side (#4353).

In the game a town with 28 food did not go to bushes 28 tiles away (forage.py), and no model can say why. Each town here
has the script of such an opponent with one way of the search, which his name says. Only the last one has not seen his
bushes. Nothing here goes into a mission. To be played on Hard.
"""

from dataclasses import dataclass, replace
from pathlib import Path

from ror_missions.conversion import civilization, new_object
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.names import object_name
from ror_missions.opponents import script_of
from ror_missions.originals import Object, Original, Player
from ror_missions.our_scripts import in_numbers, script
from ror_missions.settings import Settings
from scenarios.library import Scenario, saved
from scenarios.rome import Seat, Spot, for_rome, place

SIZE, CELL, FAR = 168, 56, 28  # `FAR` is the way from a Town Center to its bushes, in tiles.
NAME = "canticle-forage-ways.aoe2scenario"
MISSION = "forage-town"
CENTER, HOUSE, VILLAGER, CLUBMAN = 109, 70, 83, 73  # The kinds of the original.
SEND = "(up-target-objects 0 0 -1 -1)"  # What forage.py does with food that was seen.
AGAIN = "(up-modify-goal gl-forage-next c:+ 60)"
TREE = 402  # One of the many trees of the original.
ONE = "up-set-target-object search-remote c: 0"


@dataclass(frozen=True)
class Way:
    name: str
    facts: tuple[str, ...] = ()  # Further facts of the rule that sends them, and
    actions: tuple[str, ...] = ()  # what it does instead, when that is another thing.
    drop: int = 0  # A longer way to bring food (`sn-maximum-food-drop-distance`).
    again: int = 0  # Seconds until the next order, when not the usual.
    unseen: bool = False


WAYS = (
    Way("1 now"),  # As the missions have it.
    Way("2 nearest", (ONE,), ("up-target-objects 1 action-default -1 -1",)),
    Way(
        "3 move",
        (ONE,),
        ("up-get-point position-object gl-goal-x", "up-target-point gl-goal-x action-move -1 -1"),
    ),
    Way(
        "4 granary",
        (ONE, "up-pending-objects c: granary-first < 1", "can-build granary-first"),
        (
            "up-get-point position-object gl-goal-x",
            "up-set-target-point gl-goal-x",
            "up-build place-point 0 c: granary-first",
        ),
    ),
    Way("5 drop40", drop=40),
    Way("6 often", again=5),
    Way("7 unseen", unseen=True),
)


def _cell(number: int) -> tuple[int, int]:
    """Give the Town Center of the town at this place of the map, from 0 on."""
    column, row = number % 3, number // 3
    return column * CELL + 14, row * CELL + 28


def _bushes(number: int) -> list[tuple[int, int]]:
    x, y = _cell(number)
    return [(x + FAR + step % 2, y - 2 + step // 2) for step in range(8)]


def _kind(name: str) -> int:
    """Give the kind of the original for a thing of the landscape, as a kept mission has it."""
    for mission in all_missions(KEPT):
        if found := next((each.kind for each in load(mission).neutral if name in object_name(each.kind)), 0):
            return found
    raise LookupError(f"No kept mission has a {name}.")


def _town(number: int, way: Way) -> list[tuple[int, int, int]]:
    x, y = _cell(number)
    things = [(CENTER, x, y)]
    things += [(HOUSE, x - 6, y + step) for step in (-6, -2, 2, 6)]
    things += [(VILLAGER, x + 3, y - 4 + step) for step in range(10)]
    if not way.unseen:  # One who does not gather, to see the bushes.
        things.append((CLUBMAN, x + FAR - 3, y + 3))
    return things


def _settings() -> Settings:
    return {
        "town": {"forages": True, "villagers": 10, "gather": [60, 40, 0, 0], "builds": {}, "ages": {"Tool Age": 14}},
        "trains": {"Clubman": 2},
        "attack": {"first": 60, "pause": 10, "size": [2, 4], "grows": 1, "at": ["buildings"]},
    }


def made() -> Original:
    """Give the map as a mission of the original would be read: you, and a town for each way."""
    base = load(all_missions(KEPT)[0])  # For what a test of its own does not care about.
    one = replace(base.players[0], switched_off=(), switched_off_unknown=(), conditions=(), population=200)
    players: list[Player] = []
    for number, way in enumerate((None, *WAYS), start=1):
        things = _town(number - 2, way) if way else [(CENTER, 154, 154)]
        objects = tuple(
            Object(number * 1000 + i, kind, x + 0.5, y + 0.5) for i, (kind, x, y) in enumerate(things, start=1)
        )
        players.append(
            replace(
                one,
                number=number,
                name=way.name if way else "You",
                human=way is None,
                age="Tool Age",
                food=28 if way else 200,
                wood=2000,
                gold=0,
                stone=0,
                objects=objects,
            )
        )
    landscape = [(_kind("Berry Bush"), x, y) for place_ in range(len(WAYS)) for x, y in _bushes(place_)]
    landscape += [(TREE, _cell(n)[0] - 8, _cell(n)[1] + step) for n in range(len(WAYS)) for step in range(-6, 7)]
    neutral = tuple(Object(100 + i, kind, x + 0.5, y + 0.5) for i, (kind, x, y) in enumerate(landscape))
    return replace(
        base,
        width=SIZE,
        height=SIZE,
        terrain=bytes(SIZE * SIZE),
        heights=bytes(SIZE * SIZE),
        players=tuple(players),
        neutral=neutral,
        ownerless=(),
    )


def _replaced(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"The search of forage.py has changed: {old}")
    return text.replace(old, new)


def script_of_way(number: int) -> str:
    """Give the script of the town at this place in `WAYS`."""
    original, way = made(), WAYS[number]
    seat = number + 2
    text = script_of(original, MISSION, seat, _settings())  # The search is in it (appended.py).
    rules = text.split("(defrule")[1:]
    send = next(rule for rule in rules if SEND in rule and "gl-forage-next" in rule).partition("\n)")[0]
    said = _replaced(send, SEND, '(up-chat-data-to-all "seen=%d" g: gl-found-others)')
    said = _replaced(said, "    (up-compare-goal gl-found-others > 0)\n", "")
    changed = send
    if way.actions:
        facts = "".join(f"    ({each})\n" for each in way.facts)
        actions = "\n    ".join(f"({each})" for each in way.actions)
        changed = _replaced(_replaced(send, "=>", f"{facts}=>"), SEND, actions)
    # What is seen is said in front of the order, while the count of this search holds.
    order = f"(defrule{said}\n)\n\n(defrule{in_numbers(changed)}"
    text = _replaced(text, f"(defrule{send}", order)
    if way.again:
        text = _replaced(text, AGAIN, f"(up-modify-goal gl-forage-next c:+ {way.again})")
    x, y = _bushes(number)[0]
    report = f"(defconst bush-x {x})\n(defconst bush-y {y})\n{script('forage-way-report')}"
    if way.drop:
        report += f"\n(defrule\n    (true)\n=>\n    (set-strategic-number sn-maximum-food-drop-distance {way.drop})\n)"
    return f"{text}\n{in_numbers(report)}\n"


def built() -> Scenario:
    original = made()
    numbers = [each.number for each in original.players[1:]]
    friends = [(one, other) for one in numbers for other in numbers if one < other]
    seats = [
        Seat(
            each.name,
            civilization(each.civilization),
            human=each.human,
            script="" if each.human else script_of_way(each.number - 2),
            age=1,
            food=each.food,
            wood=each.wood,
        )
        for each in original.players
    ]
    scenario = for_rome(SIZE, seats, friends)
    for player in original.players:
        for each in player.objects:
            _ = place(scenario, player.number, new_object(each.kind), Spot(each.x, each.y))
    for each in original.neutral:
        _ = place(scenario, 0, new_object(each.kind), Spot(each.x, each.y))
    return scenario


def save(folder: Path) -> Path:
    """Save the map. It never writes over a file.

    Raises:
        FileExistsError: the file is there already.
    """
    target = folder / NAME
    if target.exists():
        raise FileExistsError(f"{target} exists already. Remove it, or name another folder.")
    folder.mkdir(parents=True, exist_ok=True)
    saved(built(), target)
    return target
