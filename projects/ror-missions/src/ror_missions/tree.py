"""Says what a player can still have when buildings are switched off, by the technology tree of the original.

original_tree.json holds the tree. `ror-missions tree` writes it from the data file of AoE1 DE, and no part of it is by
hand.
"""

import json
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass
from functools import cache
from importlib.resources import files
from typing import TypedDict, cast

from ror_missions.cursor import UnreadableError
from ror_missions.tree_file import Step, TreeOfTheGame

AGES = ("Stone Age", "Tool Age", "Bronze Age", "Iron Age")
FIRST_AGE = 100  # The numbers of the four ages follow each other.
CENTER = "Town Center"
BUILDINGS = (
    *("Granary", "Storage Pit", "Dock", "Barracks", "Market", "Farm", "Archery Range", "Stable", "Temple"),
    *("Government Center", "Siege Workshop", "Academy", CENTER, "House", "Wonder"),
)
KINDS = ("buildings", "people, ships, walls and towers", "technologies")


@dataclass(frozen=True)
class Reach:
    """All that a player can come to have, and the last age."""

    age: int
    things: tuple[tuple[str, ...], ...]

    def without(self, other: "Reach", off: Iterable[str] = ()) -> tuple[tuple[str, ...], ...]:
        """Give by kind what this one has and the other does not."""
        gone = set(off).union(*other.things)
        return tuple(tuple(name for name in kind if name not in gone) for kind in self.things)


def as_text(tree: TreeOfTheGame) -> str:
    """Write the tree in the form of original_tree.json, with a line for each step."""
    steps = [f'    "{number}": {json.dumps(asdict(step), ensure_ascii=False)}' for number, step in tree.steps.items()]
    lacking = [f'    "{people}": {json.dumps(off)}' for people, off in tree.lacking.items()]
    return '{{\n  "steps": {{\n{}\n  }},\n  "lacking": {{\n{}\n  }}\n}}\n'.format(
        ",\n".join(steps), ",\n".join(lacking)
    )


class _Written(TypedDict):
    name: str
    needs: list[int]
    enough: int
    place: str
    stands: str
    gives: list[str]


class _File(TypedDict):
    steps: dict[str, _Written]
    lacking: dict[str, list[int]]


def _step(written: _Written) -> Step:
    return Step(
        name=written["name"],
        needs=tuple(written["needs"]),
        enough=written["enough"],
        place=written["place"],
        stands=written["stands"],
        gives=tuple(written["gives"]),
    )


@cache
def our_tree() -> TreeOfTheGame:
    """Read original_tree.json, which `as_text` wrote."""
    found = cast("_File", json.loads(files("ror_missions").joinpath("original_tree.json").read_text(encoding="utf-8")))
    steps = {int(number): _step(written) for number, written in found["steps"].items()}
    return TreeOfTheGame(steps, {people: tuple(off) for people, off in found["lacking"].items()})


class _Player:
    """Somebody who does all that is possible, step by step."""

    def __init__(self, off: frozenset[str], standing: frozenset[str], start: int) -> None:
        self.off: frozenset[str] = off
        self.places: set[str] = set(standing) | ({CENTER} - off)
        self.done: set[int] = set()
        for number in range(FIRST_AGE, FIRST_AGE + start + 1):
            self.do(number, our_tree().steps[number])

    def can(self, number: int, step: Step) -> bool:
        if step.name in self.off:
            return False
        if step.stands and step.stands not in self.places:
            return False
        if step.place and step.place not in self.places:
            return False
        return sum(each in self.done for each in step.needs) >= step.enough and number not in self.done

    def do(self, number: int, step: Step) -> None:
        self.done.add(number)
        self.places |= {thing for thing in step.gives if thing in BUILDINGS and thing not in self.off}


def _things(done: Iterable[Step], player: _Player) -> Iterator[tuple[int, str]]:
    """Give each thing with the place of its kind in KINDS."""
    for step in done:
        for thing in step.gives:
            if thing in BUILDINGS:
                if thing in player.places and thing not in player.off:
                    yield 0, thing
            else:
                yield 1, thing
        if step.name and not step.gives and step.name not in AGES:
            yield 2, step.name


def reach(people: str, start: int, off: Iterable[str] = (), standing: Iterable[str] = ()) -> Reach:
    """Find out what a player can have. A building that stands already works, also when it is switched off."""
    tree = our_tree()
    if people and people not in tree.lacking:  # Without this, a name in another spelling would lack nothing.
        raise UnreadableError(f"We do not know the people `{people}`.")
    steps = {number: step for number, step in tree.steps.items() if number not in tree.lacking.get(people, ())}
    player = _Player(frozenset(off), frozenset(standing), start)
    while able := [number for number, step in steps.items() if player.can(number, step)]:
        for number in able:
            player.do(number, steps[number])
    found: tuple[dict[str, None], ...] = ({}, {}, {})  # They keep the order of the tree.
    for kind, name in _things((steps[number] for number in sorted(player.done)), player):
        found[kind][name] = None
    age = max(number for number in player.done if FIRST_AGE <= number < FIRST_AGE + len(AGES)) - FIRST_AGE
    return Reach(age, tuple(tuple(kind) for kind in found))


def trunks() -> Iterator[str]:
    """Give the table of what goes with each building, for a people that lacks nothing."""
    last = len(AGES) - 1
    everything = reach("", last)
    heads = (
        "Switched off",
        "Buildings that go with it",
        *(kind.capitalize() for kind in KINDS[1:]),
        "From the Stone Age",
    )
    yield f"| {' | '.join(heads)} |"
    yield "|---|---|---|---|---|"
    for building in BUILDINGS:
        if building in ("Farm", "House"):
            continue  # The original has no switch for them.
        lost = everything.without(reach("", last, [building]), [building])
        age = reach("", 0, [building]).age
        ages = "all ages" if age == last else f"not beyond the {AGES[age]}"
        yield f"| {building} | {' | '.join(', '.join(kind) or 'nothing' for kind in lost)} | {ages} |"
