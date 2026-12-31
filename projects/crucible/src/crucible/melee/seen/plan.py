"""One match: seven computer players of different civilizations, and you, who only watch.

Every computer player plays against the other six with every curse and every rule for everyone. You are their ally,
get every Boon, and do nothing. The script reads the numbers of the modifiers before and after it gives them, and then
once in each minute how each player is doing. At the end, triggers take the King from some computer players and the
Town Centers from others, to see that the two goals put exactly those out.

Two traps have to say no. One modifier is expected for you and not given, and you, who do nothing, have to fail the
rules of play.
"""

import json
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TypedDict, cast

from crucible.bench.measures import Key, Measure, measures
from crucible.bench.plan import Line
from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.civs.offer import digest
from crucible.melee.model import Kind
from crucible.melee.pool import Modifier, Pool

# The rules of play, written down before the first match. Times are minutes of the game.
CASTLE_BY = 22  # the Castle Age is reached
VILLAGERS = 30  # civilians at one time
SOLDIERS = 10  # soldiers at one time
FOUGHT = 5  # units killed and buildings razed, together: a few could be chance
ALIVE_AT = 15  # not out until then
END = 25  # the last minute that is read
# Who loses what at the end. The others lose nothing and have to stay in: 4, 7 and 8, and for the Kings also 5 and 6,
# who still have everything when the Kings fall.
KING_KILLED, TOWN_RAZED = (2, 3), (5, 6)
YOU, COMPUTERS = 1, 7
CASTLE_AGE = 2  # what the game reads in the Castle Age; 0 is the Dark Age

HARD = 1  # what the game's script calls the difficulty that a match is played on
# The numbers of a Town Center: the one that is placed, and those of its forms in later ages.
TOWN_CENTERS = (109, 71, 141, 142)
_COUNTS = tuple(f"tc{number}" for number in TOWN_CENTERS)
# Read of each player, each minute and at the end.
PLAY = ("age", "villagers", "soldiers", "kills", "razings", "out", "buildings", *_COUNTS)
BEFORE, AT_ONCE, AFTER = 0, 1, 2  # stages of the numbers
MINUTE = 100  # the stage of minute n is MINUTE + n
# After the Kings fell, after the first of two Town Centers fell, and after all did.
KINGS_GONE, FIRST_GONE, ALL_GONE = 200, 201, 202
LATER = 203  # once more, a while after all fell: the first matches end without it
TRAP = "war_drums"  # expected for you and not given

FIRST = (
    ("Britons", "Franks", "Goths", "Mongols", "Teutons", "Vikings", "Byzantines"),
    ("Persians", "Japanese", "Chinese", "Turks", "Celts", "Saracens", "Huns"),
)
_ALL_UP_TO = 60  # A modifier with more numbers than this is read in full for one player only.
# Militia, Archer, Skirmisher, Spearman, Knight, Villager, Scout, Cavalry Archer, rams, House and Barracks.
_SAMPLE = frozenset((74, 4, 7, 93, 38, 83, 293, 448, 39, 1258, 280, 70, 12))


@dataclass(frozen=True)
class Given:
    """A modifier of one player at a level. `full` says that all of its numbers are read for him."""

    player: int
    id: str
    level: int
    effects: str
    full: bool = False
    withheld: bool = False  # Planned and read, but not given: the trap.


@dataclass(frozen=True)
class Plan:
    """One match. `civs` are those of players 1 to 8, and the number of a line is its place in `lines`."""

    name: str
    mark: int
    civs: tuple[str, ...]
    given: tuple[Given, ...]
    lines: tuple[Line, ...]

    def play_line(self, player: int, what: str) -> int:
        """Give the number of the line that holds how a player is doing."""
        return len(self.lines) + (player - YOU) * len(PLAY) + PLAY.index(what)

    def difficulty_line(self) -> int:
        """Give the number of the line that holds the difficulty of the match."""
        return len(self.lines) + len(self.civs) * len(PLAY)


def shown(pool: Pool) -> tuple[Modifier, ...]:
    """Give the modifiers that a match shows: all but those that take a possibility, which no Grand Melee rolls."""
    return tuple(each for each in pool.modifiers if not each.plan)


def _level(modifier: Modifier) -> int:
    return modifier.levels or 1


def measured(catalogue: Catalogue, effects: Sequence[Effect], level: int) -> list[Measure]:
    """Give what a modifier does to each number, in the order in which the script gives it."""
    return [found for effect in tuple(effects) * level for found in measures(catalogue, effect)]


def _keys(catalogue: Catalogue, modifier: Modifier, *, full: bool) -> list[Key]:
    found = measured(catalogue, modifier.effects, 1)
    every = list(dict.fromkeys(each.key for each in found))
    if full or len(every) <= _ALL_UP_TO:
        return every
    sample: dict[Key, None] = {}
    for effect in modifier.effects:
        keys = [each.key for each in measures(catalogue, effect)]
        sample |= dict.fromkeys([k for k in keys if k.number in _SAMPLE] or keys[:3])
    return list(sample)


def _given(catalogue: Catalogue, pool: Pool) -> list[Given]:
    """Give every computer player all curses and rules for everyone, and you the Boons and the trap."""
    computers = range(YOU + 1, YOU + COMPUTERS + 1)
    every = [each for each in shown(pool) if each.kind is not Kind.BOON]
    # The big ones are read in full first, each for the player who has least to read so far.
    load = dict.fromkeys(computers, 0)
    full: dict[str, int] = {}
    for each in sorted(every, key=lambda m: (-len(_keys(catalogue, m, full=True)), m.id)):
        full[each.id] = min(load, key=lambda player: (load[player], player))
        load[full[each.id]] += len(_keys(catalogue, each, full=True))
    found = [
        Given(player, each.id, _level(each), digest(each.effects), full[each.id] == player)
        for player in computers
        for each in every
    ]
    found += [Given(YOU, each.id, 1, digest(each.effects), full=True) for each in shown(pool) if each.kind is Kind.BOON]
    trap = next(each for each in pool.modifiers if each.id == TRAP)
    return [*found, Given(YOU, trap.id, 1, digest(trap.effects), withheld=True)]


def plan(catalogue: Catalogue, pool: Pool, computers: Sequence[str], name: str, mark: int) -> Plan:
    """Give the plan of a match of these seven civilizations. You play the first of them too.

    Raises:
        ValueError: there are not seven computer players.
    """
    if len(computers) != COMPUTERS:
        raise ValueError(f"A match takes {COMPUTERS} computer players.")
    given = _given(catalogue, pool)
    modifiers = {each.id: each for each in pool.modifiers}
    lines = {
        Line(each.player, key): None for each in given for key in _keys(catalogue, modifiers[each.id], full=each.full)
    }
    return Plan(name, mark, (computers[0], *computers), tuple(given), tuple(lines))


class _Stored(TypedDict):
    name: str
    mark: int
    civs: list[str]
    given: list[dict[str, object]]
    lines: list[list[object]]


def as_stored(found: Plan) -> dict[str, object]:
    """Give a plan as a file holds it."""
    lines = [[each.player, *asdict(each.key).values()] for each in found.lines]
    given = [asdict(each) for each in found.given]
    return {"name": found.name, "mark": found.mark, "civs": list(found.civs), "given": given, "lines": lines}


def from_stored(raw: object) -> Plan:
    """Turn what a file holds into a plan."""
    kept = cast("_Stored", raw)
    lines = tuple(
        Line(cast("int", player), Key(*key))  # pyright: ignore[reportArgumentType] written by `as_stored`
        for player, *key in kept["lines"]
    )
    given = tuple(Given(**each) for each in kept["given"])  # pyright: ignore[reportArgumentType] written by `as_stored`
    return Plan(kept["name"], kept["mark"], tuple(kept["civs"]), given, lines)


def load_plan(path: Path) -> Plan:
    """Read a plan file."""
    return from_stored(cast("object", json.loads(path.read_text(encoding="utf-8"))))
