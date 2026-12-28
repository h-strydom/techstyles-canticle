"""Says where the things of a player stand: camp by camp, because a town of 300 objects says nothing as a list."""

from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator

from ror_missions.names import has_name, object_name
from ror_missions.originals import Object

NEAR = 8  # Tiles. Things that are not further apart belong to one camp.
SHOWN_CAMPS = 10
WALLS = frozenset({"Small Wall", "Medium Wall", "Fortified Wall"})
BUILDINGS = frozenset(
    {
        *("Town Center", "House", "Granary", "Storage Pit", "Dock", "Barracks", "Market", "Farm", "Archery Range"),
        *("Stable", "Temple", "Government Center", "Siege Workshop", "Academy", "Wonder", "Trade Workshop"),
        *("Sentry Tower", "Watch Tower", "Guard Tower", "Ballista Tower"),
    }
)
SCENERY = frozenset({"Flag", "Flare"})
CAPTURED = frozenset({"Artifact", "Discovery", "Ruins", "War Chest"})
NATURE = frozenset(
    {
        *("Berry Bush", "Crocodile", "Elephant", "Gazelle", "Lion", "Salmon", "Shore Fish", "Tuna", "Whale"),
        *("Gold Mine", "Stone Mine"),
    }
)


def place(thing: Object) -> str:
    return f"({int(thing.x)}, {int(thing.y)})"


def corners(things: Iterable[Object]) -> str:
    """Give the smallest area that holds all things."""
    across, down = zip(*((int(thing.x), int(thing.y)) for thing in things), strict=True)
    return f"({min(across)}, {min(down)}) to ({max(across)}, {max(down)})"


def counted(things: Iterable[Object]) -> str:
    """Count the things by name, the most frequent first."""
    found = Counter(object_name(thing.kind) for thing in things)
    ordered = sorted(found.items(), key=lambda each: (-each[1], each[0]))
    return ", ".join(name if number == 1 else f"{number} {name}" for name, number in ordered)


def camps(things: Iterable[Object], near: int = NEAR) -> list[list[Object]]:
    """Put things together that stand near each other, also over others in between. The largest camp comes first."""
    left = list(things)
    found: list[list[Object]] = []
    while left:
        camp = [left.pop(0)]
        for member in camp:  # The camp grows while we go through it.
            close = [each for each in left if max(abs(each.x - member.x), abs(each.y - member.y)) <= near]
            camp += close
            left = [each for each in left if each not in close]
        found.append(camp)
    return sorted(found, key=lambda camp: -len(camp))


def _name_of_place(camp: list[Object]) -> str:
    """A camp is known by its Town Center. Another one has the place of the thing nearest to its middle."""
    centers = [thing for thing in camp if object_name(thing.kind) == "Town Center"]
    if centers:
        return place(centers[0])
    x, y = sum(thing.x for thing in camp) / len(camp), sum(thing.y for thing in camp) / len(camp)
    return place(min(camp, key=lambda thing: (thing.x - x) ** 2 + (thing.y - y) ** 2))


def described(things: Iterable[Object]) -> Iterator[str]:
    """Give a line for each camp, and one for the walls."""
    walls: defaultdict[str, list[Object]] = defaultdict(list)
    others: list[Object] = []
    for thing in things:
        name = object_name(thing.kind)
        if name in WALLS:
            walls[name].append(thing)
        elif name not in SCENERY:
            others.append(thing)
    found = camps(others)
    shown = SHOWN_CAMPS if len(found) > SHOWN_CAMPS + 1 else len(found)
    for camp in found[:shown]:
        yield f"{_name_of_place(camp)}: {counted(camp)}"
    rest = [thing for camp in found[shown:] for thing in camp]
    if rest:
        yield f"spread out, {corners(rest)}: {counted(rest)}"
    for name, pieces in sorted(walls.items()):
        yield f"{len(pieces)} pieces of {name}, {corners(pieces)}"


def gaia(things: Iterable[Object]) -> tuple[list[Object], list[Object]]:
    """Give what waits for the person, and what changes hands. Nature and scenery are left out."""
    named = [thing for thing in things if has_name(thing.kind) and object_name(thing.kind) not in NATURE | SCENERY]
    return (
        [thing for thing in named if object_name(thing.kind) not in CAPTURED],
        [thing for thing in named if object_name(thing.kind) in CAPTURED],
    )
