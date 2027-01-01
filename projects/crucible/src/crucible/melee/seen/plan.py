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
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.bench.measures import AGE, Key, Measure, measures
from crucible.bench.plan import Line
from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.civs.offer import digest
from crucible.give.commands import things_of
from crucible.give.later import concrete, own_units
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
# The Boons of the battle matches. All others are shown by matches of their own, where nobody plays.
BATTLE_BOONS = ("deep_pockets", "head_start", "quick_masons")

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
    kind: str = "battle"  # or "boons": only numbers are read, of players who do nothing

    def play_line(self, player: int, what: str) -> int:
        """Give the number of the line that holds how a player is doing."""
        return len(self.lines) + (player - YOU) * len(PLAY) + PLAY.index(what)

    def difficulty_line(self) -> int:
        """Give the number of the line that holds the difficulty of the match."""
        return len(self.lines) + len(self.civs) * len(PLAY)


def shown(pool: Pool) -> tuple[Modifier, ...]:
    """Give the modifiers that a battle match shows: none that takes a possibility, and of the Boons the first three."""
    return tuple(
        each for each in pool.modifiers if not each.plan and (each.kind is not Kind.BOON or each.id in BATTLE_BOONS)
    )


def _level(modifier: Modifier) -> int:
    return modifier.levels or 1


def effects_for(catalogue: Catalogue, found: "Plan", player: int, effects: tuple[Effect, ...]) -> tuple[Effect, ...]:
    """Give effects with the units of this player's civilization written in."""
    return concrete(catalogue, effects, found.civs[player - 1], (), found.mark)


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


@dataclass
class _Seat:
    """One player of a match of Boons: what he gets, and the numbers that are read for him."""

    given: list[Given]
    keys: dict[Key, None]


def _seated(catalogue: Catalogue, boons: Sequence[Modifier]) -> list[_Seat]:
    """Give each Boon to the first player who has none that changes one of its numbers."""
    seats: list[_Seat] = []
    for each in sorted(boons, key=lambda m: (-len(_keys(catalogue, m, full=True)), m.id)):
        keys = dict.fromkeys(_keys(catalogue, each, full=True))
        seat = next((s for s in seats if s.keys.keys().isdisjoint(keys)), None)
        if seat is None:
            seat = _Seat([], {})
            seats.append(seat)
        seat.given.append(Given(0, each.id, 1, digest(each.effects), full=True))
        seat.keys |= keys
    return seats


def _boon_match(catalogue: Catalogue, seats: list[_Seat], trap: Modifier, name: str, mark: int) -> Plan:
    seats = [*seats, *(_Seat([], {}) for _ in range(COMPUTERS + 1 - len(seats)))]
    keys = _keys(catalogue, trap, full=True)
    place = next(n for n, s in enumerate(seats) if s.keys.keys().isdisjoint(keys))
    given = [replace(each, player=number) for number, seat in enumerate(seats, start=1) for each in seat.given]
    given.append(Given(place + 1, trap.id, 1, digest(trap.effects), full=True, withheld=True))
    seats[place].keys |= dict.fromkeys(keys)
    lines = tuple(Line(number, key) for number, seat in enumerate(seats, start=1) for key in seat.keys)
    civs = (FIRST[0][0], *FIRST[1])
    return Plan(name, mark, civs, tuple(given), lines, "boons")


def boon_plans(catalogue: Catalogue, pool: Pool, mark: int, names: Sequence[str] = ()) -> list[Plan]:
    """Give the matches that show Boons: all but those of the battle matches, or the named ones.

    Each has a mark of its own, counted up from `mark`. The trap is one of the Boons, expected for a player and not
    given to him.

    Raises:
        ValueError: there is no such Boon.
    """
    every = {each.id: each for each in pool.modifiers if each.kind is Kind.BOON}
    if unknown := [each for each in names if each not in every]:
        raise ValueError(f"There is no Boon {unknown[0]}.")
    wanted = list(names) or [each for each in every if each not in BATTLE_BOONS and not every[each].wild]
    seats = _seated(catalogue, [every[each] for each in wanted])
    groups = [seats[first : first + COMPUTERS + 1] for first in range(0, len(seats), COMPUTERS + 1)]
    trap = next(each for each in pool.modifiers if each.id == TRAP)
    return [
        _boon_match(catalogue, group, trap, f"canticle-melee-boons-{number}", mark + number - 1)
        for number, group in enumerate(groups, start=1)
    ]


# Who is given which wild Boons. Those of one player do not undo one another, so that each still shows.
WILD_SEATS = (
    ("mercenaries", "one_heart", "gold_fever", "living_fortress"),
    ("giants", "stampede", "merchant_prince"),
    ("paper_army", "open_gates"),
    ("frozen_in_time", "elephant_master", "camel_master"),
    ("boots_only", "fire_lancer_master", "eagle_master"),
    ("snipers_nest", "lancer_master", "varangian_master"),
    ("siege_party", "pilgrims_road", "old_guard", "born_ready"),
    ("castle_start", "strangers_oath", "peoples_guard"),
)
_UNITS_READ = 3  # of those that one effect reaches
# What a player in the Castle Age may put up or train with no research first. Only on these, and on his own Castle unit,
# does "switched off" read something else than before. Archery Range and Stable also ask for a Barracks.
_THERE = ("Town Center", "Watch Tower", "Stone Wall", "Castle", "Archery Range", "Stable", "Blacksmith", "Knight")
_THERE_TOO = ("Archer",)
_STARTS_LATER = frozenset(("start_age", "old_guard", "stranger", "keep_off"))


def starts_later(pool: Pool, found: "Plan", player: int) -> bool:
    """Say whether a match starts this player in the Castle Age, for what a Boon of his does."""
    wanted = {each.id for each in found.given if each.player == player and not each.withheld}
    does = {e.do for each in pool.modifiers if each.id in wanted and each.wild for e in each.effects}
    return bool(does & _STARTS_LATER)


def _off(catalogue: Catalogue, civ: str, effect: Effect) -> list[Key]:
    """Give what to read of what is switched off: things that are there before.

    Raises:
        ValueError: none of them is, so the match could not show it.
    """
    named = things_of(catalogue, effect.on)
    read = [each for each in (*_THERE, *_THERE_TOO) if each in named]
    read = read or [each for each in own_units(catalogue, civ) if each in named and not each.startswith("Elite ")]
    if not read:
        raise ValueError(f"A match cannot show that {civ} loses {', '.join(effect.on)}: nothing of it is there before.")
    numbers = {number for name in read for number in named[name]}
    return [each.key for each in measures(catalogue, effect) if each.key.number in numbers]


def _sampled(catalogue: Catalogue, civ: str, effects: tuple[Effect, ...]) -> list[Key]:
    """Give for each effect all the numbers of a few of the units that it reaches."""
    found: dict[Key, None] = {}
    for effect in effects:
        if effect.do == "keep_off":
            found |= dict.fromkeys(_off(catalogue, civ, effect))
            continue
        keys = [each.key for each in measures(catalogue, effect)]
        numbers = list(dict.fromkeys(key.number for key in keys))
        some = sorted(numbers, key=lambda n: n not in _SAMPLE)[:_UNITS_READ]
        found |= dict.fromkeys(key for key in keys if key.number in some)
    return list(found)


def wild_plan(catalogue: Catalogue, pool: Pool, name: str, mark: int) -> Plan:
    """Give the one match that shows the wild Boons, with a trap. Its players do nothing."""
    every = {each.id: each for each in pool.modifiers}
    civs = (FIRST[0][0], *FIRST[1])
    empty = Plan(name, mark, civs, (), (), "boons")
    given: list[Given] = []
    lines: dict[Line, None] = {}
    for player, seat in enumerate(WILD_SEATS, start=1):
        for each in (every[ident] for ident in seat):
            given.append(Given(player, each.id, 1, digest(each.effects), full=True))
            effects = effects_for(catalogue, empty, player, each.effects)
            lines |= {Line(player, key): None for key in _sampled(catalogue, civs[player - 1], effects)}
    later = replace(empty, given=tuple(given))
    normal = next(p for p in range(1, len(WILD_SEATS) + 1) if not starts_later(pool, later, p))
    lines[Line(normal, Key(AGE))] = None  # what the age reads where nothing has set it
    trap = every[TRAP]
    keys = _keys(catalogue, trap, full=False)
    player = next(p for p in range(1, len(civs) + 1) if not any(Line(p, key) in lines for key in keys))
    given.append(Given(player, trap.id, 1, digest(trap.effects), full=False, withheld=True))
    lines |= {Line(player, key): None for key in keys}
    return replace(empty, given=tuple(given), lines=tuple(lines))


class _Stored(TypedDict):
    name: str
    mark: int
    civs: list[str]
    given: list[dict[str, object]]
    lines: list[list[object]]
    kind: NotRequired[str]  # a record from before the matches of Boons has none


def as_stored(found: Plan) -> dict[str, object]:
    """Give a plan as a file holds it."""
    lines = [[each.player, *asdict(each.key).values()] for each in found.lines]
    given = [asdict(each) for each in found.given]
    plain: dict[str, object] = {
        "name": found.name,
        "mark": found.mark,
        "civs": list(found.civs),
        "given": given,
        "lines": lines,
    }
    return plain | ({"kind": found.kind} if found.kind != "battle" else {})


def from_stored(raw: object) -> Plan:
    """Turn what a file holds into a plan."""
    kept = cast("_Stored", raw)
    lines = tuple(
        Line(cast("int", player), Key(*key))  # pyright: ignore[reportArgumentType] written by `as_stored`
        for player, *key in kept["lines"]
    )
    given = tuple(Given(**each) for each in kept["given"])  # pyright: ignore[reportArgumentType] written by `as_stored`
    return Plan(kept["name"], kept["mark"], tuple(kept["civs"]), given, lines, kept.get("kind", "battle"))


def load_plan(path: Path) -> Plan:
    """Read a plan file."""
    return from_stored(cast("object", json.loads(path.read_text(encoding="utf-8"))))
