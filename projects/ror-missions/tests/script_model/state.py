"""What a running script holds: goals, timers, searches, groups and marks, and the assumptions about them."""

import random
from collections import Counter
from dataclasses import dataclass, field

from script_model.kinds import LINE
from script_model.men import UNMARKED, Man, Spot

GROUP_HOLDS = 40  # So many go into one group (F-0046, a reading there).
PASS = 2  # Seconds of the game for one run through the rules (an assumption).


@dataclass(frozen=True)
class Assumptions:
    """What no finding says for sure. What the tests rely on has to hold with each of them switched."""

    at_once: bool = False  # A new group counts at once. Else only in the next pass (comments in our scripts).
    ungrouped: int = UNMARKED  # What a man without a mark reads. -2 by F-0052, 0 as a public list may mean.


@dataclass
class Order:
    pass_of: int
    rule: int
    to: Spot
    before: Spot | None = None  # Where he was sent before he was sent here.


@dataclass
class State:
    names: dict[str, int]
    level: int  # 3 Easy, 2 Moderate, 1 Hard, as a script counts them.
    assumed: Assumptions
    home: Spot
    own: int = 2  # The number of the player whose script runs.
    # The seconds in which the camp of the person can be seen.
    sight: tuple[int, int] = field(default=(0, 10**6), kw_only=True)
    goals: dict[int, int] = field(default_factory=dict)
    time: int = 0
    timers: dict[int, int] = field(default_factory=dict)
    rang: set[int] = field(default_factory=set)
    men: list[Man] = field(default_factory=list)
    made: int = 0
    ours: list[Man] = field(default_factory=list)
    theirs: list[Spot] = field(default_factory=list)
    between: tuple[int, int] = (-1, -1)
    point: Spot = (0, 0)
    target: Man | Spot | None = None
    groups: dict[int, list[Man]] = field(default_factory=dict)  # What a script made.
    counted: dict[int, list[Man]] = field(default_factory=dict)  # What the game counts in this pass.
    camp: Spot | None = None  # The person, who is one place.
    signals: set[int] = field(default_factory=set)
    yards: dict[int, Spot] = field(default_factory=dict)
    gather: dict[Spot, Spot] = field(default_factory=dict)  # From a building to its gather point.
    # When each unit id can next be trained. Each has a building of its own (an assumption).
    trains_at: dict[int, int] = field(default_factory=dict)
    rule: int = 0  # The one that runs.
    log: list[tuple[int, int, list[Man]]] = field(default_factory=list)  # Second, group, who.
    orders: dict[int, Order] = field(default_factory=dict)  # The last order to walk of each man, by his number.
    crossed: list[str] = field(default_factory=list)
    # For each man at home, how often he was sent back to where he had just been called from, in the quiet minutes.
    tossed: Counter[str] = field(default_factory=Counter)
    unknown: set[str] = field(default_factory=set)
    counted_at: tuple[int, int] = (-1, -1)
    of_line: Counter[str] = field(default_factory=Counter)
    by_kind: dict[int, list[Man]] = field(default_factory=dict)  # By class and by unit id, the oldest first.
    sorted_at: int = -1  # How many had come when `by_kind` was made. -1 after a death.
    dice: random.Random = field(default_factory=lambda: random.Random(1))  # Who dies is the same in every run.

    def add(self, unit: int, name: str, kind: int, at: Spot) -> None:
        self.men.append(Man(self.made, unit, name, kind, *at))
        self.made += 1

    def value(self, word: str) -> int:
        if word in self.names:
            return self.names[word]
        return int(word) if word.lstrip("-").isdigit() else 0

    def of_kind(self, kind: int) -> list[Man]:
        """Give those of a class or a unit id. The two have numbers of their own."""
        if self.sorted_at != self.made:
            self.by_kind, self.sorted_at = {}, self.made
            for man in self.men:
                for key in {man.kind, man.unit}:
                    self.by_kind.setdefault(key, []).append(man)
        return self.by_kind.get(kind, [])

    def goal(self, number: int) -> int:
        return self.goals.get(number, -1)  # A goal begins with -1.

    def place(self, number: int) -> Spot:
        return self.goals.get(number, -1), self.goals.get(number + 1, -1)

    def set_place(self, number: int, at: Spot) -> None:
        self.goals[number], self.goals[number + 1] = int(at[0]), int(at[1])

    def members(self, group: int) -> list[Man]:
        return self.counted.get(group, [])

    def count(self, name: str) -> int:
        """Count those of the whole upgrade line, once in each pass (and again after somebody came)."""
        line, stamp = LINE.get(name, name), (self.time, self.made)
        if stamp != self.counted_at:
            self.counted_at, self.of_line = stamp, Counter(LINE.get(each.name, each.name) for each in self.men)
        return self.of_line[line]
