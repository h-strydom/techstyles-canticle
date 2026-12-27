"""Reads an original mission of AoE1 DE: players, objects, map and victory.

The file also holds the mission's own AI, by name and as text. The reader steps over both by their length, and never
turns them into text (standards/opponents.md, OPP-2). It steps over stories, hints and pictures too, until a build
needs them.

The order of the values comes from the owner's older converter, which read all 61 missions of the ten campaigns to
the last byte.
"""

import zlib
from collections.abc import Mapping
from dataclasses import dataclass, field

from ror_missions.cursor import Cursor, UnreadableError

VERSION = 3.13
PLACES = 16  # A file has room for this many players, and only 8 of them can own something.
PLACES_ON_THE_MAP = 8
MESSAGES = 5
CINEMATICS = 4
AI_PARTS = 3
SEPARATOR = b"\x9d\xff\xff\xff"
OLD_CONDITIONS = 11520  # Bytes of a form that the game does not use any more.
LARGEST_MAP = 512
STANCES = {0, 1, 3}  # Ally, neutral and enemy.
OWNERS = 9  # Nobody and 8 players.
LARGEST_MISSION = 16 * 2**20  # Bytes, unpacked. The largest of the 61 missions has less than one million.

AGES = ("Stone Age", "Tool Age", "Bronze Age", "Iron Age", "after the Iron Age")
# The files hold no colour. The game gives it by the number of the player, and its own texts name it.
COLOURS = ("blue", "red", "yellow", "brown", "orange", "green", "purple", "cyan")
# Return of Rome has no brown. Its grey is left out, because players know it as the colour of Gaia.
LACKING = "brown"
STAND_INS = ("purple", "cyan", "green", "orange", "yellow", "red", "blue")
MODES = ("standard", "conquest", "score", "time", "custom")
SETTINGS = ("conquest", "ruins", "artifacts", "discoveries", "exploration", "gold", "all conditions", "mode")
# The file has 20 places for each player, and the editor of the game names the first 16. The last 4 are 0 for 7 of the
# players in the 61 missions, and we do not know what they switch.
SWITCHES = 20
SWITCHED = (
    *("Granary", "Storage Pit", "Dock", "Barracks", "Market", "Archery Range", "Stable", "Temple"),
    *("Government Center", "Siege Workshop", "Academy", "Tool Age", "Bronze Age", "Iron Age", "Town Center", "Wonder"),
)
CONDITIONS = (
    *("capture", "create", "destroy", "destroy several", "bring to an area", "bring to an object"),
    *("have", "explore", "create in an area", "destroy all", "defeat a player"),
)


@dataclass(frozen=True)
class Object:
    """A unit, a building or a piece of scenery on the map."""

    id: int
    kind: int
    x: float
    y: float
    z: float = 0
    rotation: float = 0
    state: int = 2  # 2 for almost all. We do not know what the few others mean.


@dataclass(frozen=True)
class Condition:
    """One thing that a player must do to win. What a kind does not use is 0 or -1."""

    kind: str
    object_kind: int
    player: int
    area: tuple[int, ...]
    number: int
    amount: int
    moved: int
    target: int


@dataclass(frozen=True)
class Player:
    """A player who takes part."""

    number: int
    name: str
    human: bool
    civilization: int
    age: str
    food: int
    wood: int
    gold: int
    stone: int
    population: int
    switched_off: tuple[str, ...]
    switched_off_unknown: tuple[int, ...]  # Numbers of switches whose meaning we do not know.
    stances: tuple[int, ...]
    objects: tuple[Object, ...]
    conditions: tuple[Condition, ...]
    wins_with_allies: bool

    @property
    def colour(self) -> str:
        return COLOURS[self.number - 1]

    @property
    def plays(self) -> bool:
        """Say whether a person plays him. The Caravan marks three computer players as human too."""
        return self.human and self.number == 1


@dataclass(frozen=True)
class Original:
    """What we read of a mission."""

    width: int
    height: int
    terrain: bytes  # One for each tile, row by row from (0, 0).
    heights: bytes
    victory: Mapping[str, int]  # Read-only when the mission is kept: its callers share it.
    players: tuple[Player, ...]
    neutral: tuple[Object, ...]
    ownerless: tuple[Object, ...] = ()  # Their owner does not take part.
    messages: tuple[int, ...] = ()  # The numbers of the texts: what to do, hints, victory, defeat and history.


@dataclass
class _Head:
    names: list[str] = field(default_factory=list)
    records: list[tuple[int, ...]] = field(default_factory=list)
    messages: list[int] = field(default_factory=list)


@dataclass
class _Rules:
    victory: dict[str, int]
    stances: list[tuple[int, ...]]
    switches: list[tuple[int, ...]]
    ages: tuple[int, ...]


@dataclass
class _Owned:
    """What the players own and want, by their place. The first list of objects is nobody's."""

    stocks: list[tuple[int, ...]]
    objects: list[tuple[Object, ...]]
    wishes: list[tuple[bool, tuple[Condition, ...]]]


def _name(names: tuple[str, ...], number: int, what: str) -> str:
    if not 0 <= number < len(names):
        raise UnreadableError(f"We do not know {what} {number}.")
    return names[number]


def _unpacked(content: bytes) -> bytes:
    cursor = Cursor(content)
    cursor.skip(4)
    cursor.skip(cursor.number("I"))
    unpacker = zlib.decompressobj(-zlib.MAX_WBITS)
    try:
        found = unpacker.decompress(content[cursor.place :], LARGEST_MISSION)
    except zlib.error as problem:
        raise UnreadableError("The packed part is damaged.") from problem
    if len(found) >= LARGEST_MISSION:
        raise UnreadableError(f"The packed part has more than {LARGEST_MISSION} bytes.")
    if not unpacker.eof:
        raise UnreadableError("The packed part ends too early.")
    if unpacker.unused_data:
        raise UnreadableError(f"{len(unpacker.unused_data)} bytes are left behind the packed part.")
    return found


def _head(cursor: Cursor) -> _Head:
    cursor.skip(4)
    (version,) = cursor.fractions(1)
    if round(version, 3) != VERSION:
        raise UnreadableError(f"The mission has version {version:.3f}, and we know only {VERSION}.")
    head = _Head(names=[cursor.name() for _ in range(PLACES)])
    cursor.skip(4 * PLACES)
    head.records = [cursor.numbers("I", 4) for _ in range(PLACES)]
    cursor.skip(9)
    for _ in range(1 + MESSAGES):
        cursor.skip_text()
    for _ in range(MESSAGES):
        head.messages.append(cursor.number("i"))
        cursor.skip_text()
    for _ in range(CINEMATICS):
        cursor.skip_text()
    if cursor.number("I"):
        raise UnreadableError("The mission holds a picture, and we do not know its form.")
    cursor.skip(10)
    return head


def _skip_ai(cursor: Cursor) -> None:
    """Step over the names of the AI's parts, and then over the parts."""
    for _ in range(PLACES * AI_PARTS):
        cursor.skip_short()
    for _ in range(PLACES):
        cursor.skip(sum(cursor.numbers("I", AI_PARTS)))


def _rules(cursor: Cursor) -> _Rules:
    cursor.expect(SEPARATOR * 2, "separator before the rules")
    victory: dict[str, int] = dict(zip(SETTINGS, cursor.numbers("i", len(SETTINGS)), strict=True))
    cursor.skip(8)
    stances = [cursor.numbers("i", PLACES) for _ in range(PLACES)]
    cursor.skip(OLD_CONDITIONS)
    cursor.expect(SEPARATOR, "separator after the stances")
    cursor.skip(4 * PLACES)
    switches = [cursor.numbers("i", SWITCHES) for _ in range(PLACES)]
    cursor.skip(12)
    ages = cursor.numbers("i", PLACES)
    cursor.expect(SEPARATOR, "separator before the map")
    cursor.skip(8)
    return _Rules(victory, stances, switches, ages)


def _map(cursor: Cursor) -> tuple[int, int, bytes]:
    width, height = cursor.numbers("I", 2)
    if not (0 < width <= LARGEST_MAP and 0 < height <= LARGEST_MAP):
        raise UnreadableError(f"The map would be {width} by {height}.")
    return width, height, cursor.take(3 * width * height)


def _owners(cursor: Cursor) -> int:
    owners = cursor.number("I")
    if owners != OWNERS:
        raise UnreadableError(f"The mission counts {owners} owners, and we expect {OWNERS}.")
    return owners


def _objects(cursor: Cursor, width: int, height: int) -> tuple[Object, ...]:
    found: list[Object] = []
    for _ in range(cursor.number("I")):
        x, y, z = cursor.fractions(3)
        number, kind = cursor.number("I"), cursor.number("H")
        state = cursor.number("B")
        (rotation,) = cursor.fractions(1)
        if not (-1 <= x <= width + 1 and -1 <= y <= height + 1):
            raise UnreadableError(f"Object {number} stands outside the map.")
        found.append(Object(number, kind, x, y, z, rotation, state))
    return tuple(found)


def _condition(cursor: Cursor) -> Condition:
    kind = _name(CONDITIONS, cursor.number("B"), "the condition")
    object_kind, player = cursor.numbers("i", 2)
    area = tuple(int(each) for each in cursor.fractions(4))
    number, amount, moved, target = cursor.numbers("i", 4)
    cursor.skip(3)
    return Condition(kind, object_kind, player, area, number, amount, moved, target)


def _wishes(cursor: Cursor) -> list[tuple[bool, tuple[Condition, ...]]]:
    """Read for each player whether allies win together, and what the player must do to win."""
    places = _owners(cursor) - 1
    found: list[tuple[bool, tuple[Condition, ...]]] = []
    for _ in range(places):
        cursor.skip_short()
        cursor.skip(12)
        with_allies = cursor.number("B") == 1
        cursor.skip(5 * cursor.number("H"))
        cursor.skip(4)
        count = cursor.number("I")
        cursor.skip(1)
        found.append((with_allies, tuple(_condition(cursor) for _ in range(count))))
        cursor.skip(8)
    return found


def _stances(row: tuple[int, ...]) -> tuple[int, ...]:
    if not set(row) <= STANCES:
        raise UnreadableError("A player sees another in a way that we do not know.")
    return row


def _player(place: int, head: _Head, rules: _Rules, owned: _Owned) -> Player:
    food, wood, gold, stone, population = owned.stocks[place]
    off = [number for number, on in enumerate(rules.switches[place]) if on == 0]
    with_allies, conditions = owned.wishes[place]
    return Player(
        number=place + 1,
        name=head.names[place],
        human=bool(head.records[place][1]),
        civilization=head.records[place][2],
        age=_name(AGES, rules.ages[place], "the age"),
        food=food,
        wood=wood,
        gold=gold,
        stone=stone,
        population=population,
        switched_off=tuple(SWITCHED[number] for number in off if number < len(SWITCHED)),
        switched_off_unknown=tuple(number for number in off if number >= len(SWITCHED)),
        stances=_stances(rules.stances[place]),
        objects=owned.objects[place + 1],
        conditions=conditions,
        wins_with_allies=with_allies,
    )


def read(content: bytes) -> Original:
    """Read the scenario file of a mission to its last byte.

    Raises:
        UnreadableError: the file is damaged, or has a form that we do not know.
    """
    cursor = Cursor(_unpacked(content))
    head = _head(cursor)
    _skip_ai(cursor)
    rules = _rules(cursor)
    width, height, tiles = _map(cursor)
    owners = _owners(cursor)
    owned = _Owned(
        stocks=[tuple(map(int, cursor.fractions(5))) for _ in range(owners - 1)],
        objects=[_objects(cursor, width, height) for _ in range(owners)],
        wishes=_wishes(cursor),
    )
    cursor.end()
    active = [place for place, record in enumerate(head.records) if record[0]]
    if any(place >= PLACES_ON_THE_MAP for place in active):
        raise UnreadableError("A player takes part who has no place on the map.")
    absent = [things for place, things in enumerate(owned.objects[1:]) if place not in active]
    ownerless = tuple(thing for things in absent for thing in things)
    players = tuple(_player(place, head, rules, owned) for place in active)
    return Original(
        width,
        height,
        tiles[::3],
        tiles[1::3],
        rules.victory,
        players,
        owned.objects[0],
        ownerless,
        tuple(head.messages),
    )


def colour_in_rome(player: Player, players: tuple[Player, ...]) -> str:
    """Give the colour of a player in Return of Rome: his own, or the first stand-in that nobody of the mission has."""
    if player.colour != LACKING:
        return player.colour
    taken = {each.colour for each in players}
    return next((colour for colour in STAND_INS if colour not in taken), "")
