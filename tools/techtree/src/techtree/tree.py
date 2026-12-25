"""The model: what a game's data says about things, technologies and civilizations.

Nothing here is decided for one player. `rules` does that. One JSON form holds every game, and `game_data` or another
reader writes it.
"""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import NamedTuple, TypedDict, cast

FORM = 2  # Goes up when the JSON form changes.
FOOD, WOOD, STONE, GOLD = range(4)  # The game's own numbers for resources.
RESOURCES = ("food", "wood", "stone", "gold")
BUILDING, UNIT, TECHNOLOGY = "buildings", "people, ships, walls and towers", "technologies"
GROUPS = (BUILDING, UNIT, TECHNOLOGY)


class UnreadableError(Exception):
    """The data is damaged, or has a form that we do not know."""


class UnknownNameError(Exception):
    """Nothing in the game has this name or number."""


class Command(NamedTuple):
    """One command of an effect, as the game stores it. `rules` says what the numbers mean."""

    kind: int
    a: int
    b: int
    c: int
    d: float


class Place(NamedTuple):
    """Where something is made or researched, and how long that takes."""

    thing: int
    seconds: int


type Cost = dict[int, int]


@dataclass(frozen=True)
class Thing:
    """A unit or a building. Each form of it in a later age is another thing."""

    name: str  # Empty when the player never sees it.
    group: str = UNIT
    kind: int = -1  # The game's class, such as archers. Bonuses name it.
    places: tuple[Place, ...] = ()
    cost: Cost = field(default_factory=dict[int, int])
    on: bool = False  # It can be made from the start, without a technology.
    starts: int = -1  # This technology is done when the thing stands.
    becomes: tuple[int, ...] = ()  # What else is there when it is finished, or what it can turn into.
    builds: tuple[int, ...] = ()  # What it can build, although it is not a villager.
    inside: str = ""  # The name that the makers use.
    button: bool = True  # Without one in any menu, a player cannot make it, whatever else the data says.

    @property
    def called(self) -> str:
        """Give the name without what stands in brackets, such as "Trebuchet (Packed)": it is the same to a player."""
        return self.name.partition(" (")[0]


@dataclass(frozen=True)
class Technology:
    """Something that is researched, or that happens by itself."""

    name: str  # Empty when the player never sees it.
    needs: tuple[int, ...] = ()
    enough: int = 0  # How many of `needs` are enough.
    places: tuple[Place, ...] = ()
    cost: Cost = field(default_factory=dict[int, int])
    people: int = -1  # Only for this civilization.
    mode: int = 0  # Above 1: only in this mode of the game. Below 0: not in that mode.
    does: tuple[Command, ...] = ()
    inside: str = ""  # The name that the makers use.


class Change(NamedTuple):
    """How a thing differs for one civilization, before any bonus."""

    on: bool
    places: tuple[Place, ...]


@dataclass(frozen=True)
class People:
    """A civilization."""

    number: int
    tree: tuple[Command, ...] = ()  # What it lacks, and most of its bonuses.
    team: tuple[Command, ...] = ()  # What its allies get too.
    changes: dict[int, Change] = field(default_factory=dict[int, Change])
    inside: str = ""  # The name that scenario files use.


class Age(NamedTuple):
    """An age is a technology. `started` is one more that is done when the game begins in this age."""

    name: str
    technology: int
    started: int = -1


@dataclass(frozen=True)
class Tree:
    """The whole tree of one game."""

    game: str
    source: str  # The SHA-256 of the data file.
    ages: tuple[Age, ...]
    center: int  # The town center that stands. `foundation` is what villagers build.
    foundation: int
    builder: int
    villagers: tuple[int, ...]
    things: dict[int, Thing]
    technologies: dict[int, Technology]
    peoples: dict[str, People]

    def people(self, name: str) -> People:
        """Find a civilization by its name, in any case.

        Raises:
            UnknownNameError: the game has no such civilization.
        """
        found = {each.casefold(): people for each, people in self.peoples.items()}
        if name.casefold() not in found:
            raise UnknownNameError(f"{self.game} has no civilization {name}. It has: {', '.join(self.peoples)}.")
        return found[name.casefold()]

    def save(self, path: Path) -> None:
        """Write the JSON form, with a line for each thing and technology."""
        whole = {"form": FORM, **asdict(self)}
        parts: list[str] = []
        for name, value in whole.items():
            if isinstance(value, dict):
                rows = (f"    {json.dumps(str(key))}: {_line(each)}" for key, each in cast("_Rows", value).items())
                parts.append(f"  {json.dumps(name)}: {{\n" + ",\n".join(rows) + "\n  }")
            else:
                parts.append(f"  {json.dumps(name)}: {_line(value)}")
        path.parent.mkdir(parents=True, exist_ok=True)
        _ = path.write_text("{\n" + ",\n".join(parts) + "\n}\n", encoding="utf-8")


type _Rows = dict[int | str, object]


def _line(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


type _Pairs = list[tuple[int, int]]


class _Thing(TypedDict):
    name: str
    group: str
    kind: int
    places: _Pairs
    cost: dict[str, int]
    on: bool
    starts: int
    becomes: list[int]
    builds: list[int]
    inside: str
    button: bool


class _Technology(TypedDict):
    name: str
    needs: list[int]
    enough: int
    places: _Pairs
    cost: dict[str, int]
    people: int
    mode: int
    does: list[tuple[int, int, int, int, float]]
    inside: str


class _People(TypedDict):
    number: int
    tree: list[tuple[int, int, int, int, float]]
    team: list[tuple[int, int, int, int, float]]
    changes: dict[str, tuple[bool, _Pairs]]
    inside: str


class _Tree(TypedDict):
    form: int
    game: str
    source: str
    ages: list[tuple[str, int, int]]
    center: int
    foundation: int
    builder: int
    villagers: list[int]
    things: dict[str, _Thing]
    technologies: dict[str, _Technology]
    peoples: dict[str, _People]


def _places(rows: _Pairs) -> tuple[Place, ...]:
    return tuple(Place(*row) for row in rows)


def _cost(rows: dict[str, int]) -> Cost:
    return {int(kind): amount for kind, amount in rows.items()}


def _commands(rows: list[tuple[int, int, int, int, float]]) -> tuple[Command, ...]:
    return tuple(Command(*row) for row in rows)


def _thing(row: _Thing) -> Thing:
    return Thing(
        name=row["name"],
        group=row["group"],
        kind=row["kind"],
        places=_places(row["places"]),
        cost=_cost(row["cost"]),
        on=row["on"],
        starts=row["starts"],
        becomes=tuple(row["becomes"]),
        builds=tuple(row["builds"]),
        inside=row["inside"],
        button=row["button"],
    )


def _technology(row: _Technology) -> Technology:
    return Technology(
        name=row["name"],
        needs=tuple(row["needs"]),
        enough=row["enough"],
        places=_places(row["places"]),
        cost=_cost(row["cost"]),
        people=row["people"],
        mode=row["mode"],
        does=_commands(row["does"]),
        inside=row["inside"],
    )


def _people(row: _People) -> People:
    changes = {int(number): Change(on, _places(places)) for number, (on, places) in row["changes"].items()}
    return People(row["number"], _commands(row["tree"]), _commands(row["team"]), changes, row["inside"])


def load(path: Path) -> Tree:
    """Read the JSON form.

    Raises:
        UnreadableError: the file is missing, damaged or from another version of this tool.
    """
    try:
        raw = cast("_Tree", json.loads(path.read_text(encoding="utf-8")))
        if raw["form"] != FORM:
            raise UnreadableError(f"{path} has form {raw['form']}, and this tool reads {FORM}. Make it again.")
        return Tree(
            game=raw["game"],
            source=raw["source"],
            ages=tuple(Age(*row) for row in raw["ages"]),
            center=raw["center"],
            foundation=raw["foundation"],
            builder=raw["builder"],
            villagers=tuple(raw["villagers"]),
            things={int(number): _thing(row) for number, row in raw["things"].items()},
            technologies={int(number): _technology(row) for number, row in raw["technologies"].items()},
            peoples={name: _people(row) for name, row in raw["peoples"].items()},
        )
    except FileNotFoundError as problem:
        raise UnreadableError(f"There is no {path}. `techtree make` writes it from an installation.") from problem
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as problem:
        raise UnreadableError(f"{path} is damaged ({type(problem).__name__}).") from problem
