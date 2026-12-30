"""Puts tests on as few maps as they fit, each in a cell with wide deep water around it, and builds the maps."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from ror_missions.suite.cell import Area, Cell
from ror_missions.suite.entry import ENEMY, NEUTRAL, PERSON, STANCES, Entry, Part
from scenarios.library import Scenario, new_trigger, saved
from scenarios.rome import PLAYERS, Spot, for_rome, lay, place, set_stance

DEEP_WATER, GRASS = 22, 0
TOWN_CENTER = 109
HEIGHT = 1  # All ground lies equally high, so nobody shoots farther from a hill.
# Tiles of deep water between two cells. The longest range of a unit in the game's data is 16, that of a hero's
# Catapult, and no cell has ships beside its border.
WATER = 20
EDGE = 4  # Tiles of water between a cell and the edge of the map.
HOME = 9  # The cell of a player who takes part in many tests. His Town Center keeps him in the game.
SIZES = (120, 144, 168, 200, 220, 240)  # The sizes of square maps that the editor offers.
MOST_LINES = 24  # Results on one screen. A first guess, until a picture shows how many fit.


class TargetExistsError(Exception):
    """The file to write is there already."""


@dataclass(frozen=True)
class Map:
    """A map that is ready to be saved, and what a reader of its picture must know."""

    scenario: Scenario
    names: tuple[str, ...]
    seconds: int


def _people(entries: Sequence[Entry]) -> list[Part]:
    """Return the players in the order of their numbers: the person, then the shared ones, then the others."""
    named = dict.fromkeys(part for entry in entries for part in entry.parts if part != PERSON)
    return [PERSON, *(part for part in named if part.shared), *(part for part in named if not part.shared)]


def _packed(sizes: Sequence[tuple[int, int]], width: int) -> tuple[list[tuple[int, int]], int]:
    """Put rectangles in rows, the highest first. Return their corners, and how much height they need."""
    corners = [(0, 0)] * len(sizes)
    x, y, row = EDGE, EDGE, 0
    for number in sorted(range(len(sizes)), key=lambda each: (-sizes[each][1], -sizes[each][0])):
        wide, high = sizes[number]
        if x > EDGE and x + wide + EDGE > width:
            x, y, row = EDGE, y + row + WATER, 0
        corners[number] = (x, y)
        x, row = x + wide + WATER, max(row, high)
    return corners, y + row + EDGE


def _homes(entries: Sequence[Entry]) -> list[Part]:
    return [part for part in _people(entries) if part.shared]


def _size(entries: Sequence[Entry]) -> int | None:
    """Return the smallest map for these tests, or nothing when none is large enough."""
    sizes = [entry.size for entry in entries] + [(HOME, HOME)] * len(_homes(entries))
    widest = max(wide for wide, _ in sizes) + 2 * EDGE
    return next((size for size in SIZES if size >= widest and _packed(sizes, size)[1] <= size), None)


def planned(entries: Sequence[Entry]) -> list[list[Entry]]:
    """Share the tests out. Each goes to the first map with room for its players, its cell and its line.

    Raises:
        ValueError: two tests have the same name, or one does not fit on a map of its own.
    """
    if len({entry.name for entry in entries}) != len(entries):
        raise ValueError("Two tests have the same name.")
    maps: list[list[Entry]] = []
    for entry in entries:
        for tests in maps:
            more = [*tests, entry]
            if (
                entry.locked == tests[0].locked
                and len(more) <= MOST_LINES
                and len(_people(more)) <= PLAYERS
                and _size(more)
            ):
                tests.append(entry)
                break
        else:
            if len(_people([entry])) > PLAYERS or not _size([entry]):
                raise ValueError(f"{entry.name} does not fit on any map.")
            maps.append([entry])
    return maps


def _stances(entries: Sequence[Entry]) -> Iterator[tuple[Part, Part, int]]:
    """Say how the players see each other. Two tests with the same pair must agree."""
    for one, other in combinations(_people(entries), 2):
        fixed = STANCES.get((one, other), STANCES.get((other, one)))
        asked = {
            ENEMY if (one, other) in entry.enemies or (other, one) in entry.enemies else fixed or NEUTRAL
            for entry in entries
            if one in entry.parts and other in entry.parts
        }
        if fixed is not None and asked <= {fixed or NEUTRAL}:
            yield one, other, fixed
        elif fixed is None and len(asked) <= 1:
            yield one, other, asked.pop() if asked else NEUTRAL
        else:
            raise ValueError(f"The tests do not agree on how {one.seat.name} and {other.seat.name} see each other.")


def built(entries: Sequence[Entry]) -> Map:
    """Build one map with these tests. One test alone gives a small map, with the same cell in it.

    Raises:
        ValueError: they do not fit on one map.
    """
    size = _size(entries)
    people = _people(entries)
    if size is None or len(people) > PLAYERS:
        raise ValueError("These tests do not fit on one map.")
    scenario = for_rome(size, [part.seat for part in people])
    if len({entry.locked for entry in entries}) > 1:
        raise ValueError("Locked and unlocked tests cannot share a map.")
    scenario.option_manager.lock_teams = entries[0].locked
    seats: dict[object, int] = {part: number for number, part in enumerate(people, start=1)}
    for one, other, stance in _stances(entries):
        set_stance(scenario, seats[one], seats[other], stance)
        set_stance(scenario, seats[other], seats[one], stance)
    homes = _homes(entries)
    corners, _ = _packed([entry.size for entry in entries] + [(HOME, HOME)] * len(homes), size)
    ground = [DEEP_WATER] * size**2
    sizes = [entry.size for entry in entries] + [(HOME, HOME)] * len(homes)
    areas = [Area(x, y, x + wide - 1, y + high - 1) for (x, y), (wide, high) in zip(corners, sizes, strict=True)]
    for area in areas:
        for y in range(area.y1, area.y2 + 1):
            ground[y * size + area.x1 : y * size + area.x2 + 1] = [GRASS] * (area.x2 - area.x1 + 1)
    lay(scenario, ground, [HEIGHT] * size**2)
    for part, area in zip(homes, areas[len(entries) :], strict=True):
        _ = place(scenario, seats[part], TOWN_CENTER, Spot(area.x1 + HOME / 2, area.y1 + HOME / 2))
    last = 0
    for number, (entry, area) in enumerate(zip(entries, areas, strict=False), start=1):
        cell = Cell(scenario, f"{number:02} {entry.name}", area, seats)
        entry.build(cell)
        last = max(last, cell.finish())
    end = new_trigger(scenario, "The suite is over")
    _ = end.new_condition.timer(timer=last + 5)
    _ = end.new_effect.display_instructions(
        source_player=1, display_time=600, message="All tests are over. Take a picture of the results."
    )
    return Map(scenario, tuple(entry.name for entry in entries), last + 5)


def save(entries: Sequence[Entry], folder: Path, name: str) -> tuple[Path, Map]:
    """Save a map of these tests. It never writes over a file."""
    target = folder / f"canticle-suite-{name}.aoe2scenario"
    if target.exists():
        raise TargetExistsError(f"{target} exists already. Remove it, or name another folder.")
    folder.mkdir(parents=True, exist_ok=True)
    made = built(entries)
    saved(made.scenario, target)
    return target, made
