"""Reads a rolled battle back from the save file."""

from typing import NotRequired, TypedDict

from crucible.goals import CONQUER, GOALS
from crucible.melee.model import Chosen, Enemy, Rolled, Side
from crucible.melee.prices import DIFFICULTIES


class StoredChosen(TypedDict):
    """A rolled modifier as it stands in the file."""

    id: str
    name: str
    level: int
    points: int


class _Enemy(TypedDict):
    civ: str
    curses: list[StoredChosen]


class StoredRolled(TypedDict):
    """A rolled battle as it stands in the file."""

    number: int
    seed: int
    difficulty: str
    potential: int
    side: str
    enemies: list[_Enemy]
    ally: str
    globals: list[StoredChosen]
    boons: list[StoredChosen]
    goal: NotRequired[str]  # a save from before the goals has none
    dials: NotRequired[list[list[str]]]  # nor one from before the themes any
    chaos: NotRequired[int]  # nor one from before Chaos these two
    ally_gifts: NotRequired[list[StoredChosen]]


def chosen(raw: list[StoredChosen]) -> tuple[Chosen, ...]:
    """Convert rolled modifiers."""
    return tuple(Chosen(str(c["id"]), str(c["name"]), int(c["level"]), int(c["points"])) for c in raw)


def rolled(raw: StoredRolled) -> Rolled:
    """Convert each value, so that a wrong one is found here and not in the middle of the game."""
    if raw["difficulty"] not in DIFFICULTIES or not raw["enemies"]:
        raise ValueError("No battle of this game.")
    return Rolled(
        number=int(raw["number"]),
        seed=int(raw["seed"]),
        difficulty=raw["difficulty"],
        potential=int(raw["potential"]),
        side=Side(raw["side"]),
        enemies=tuple(Enemy(str(e["civ"]), chosen(e["curses"])) for e in raw["enemies"]),
        ally=str(raw["ally"]),
        globals=chosen(raw["globals"]),
        boons=chosen(raw["boons"]),
        goal=GOALS[raw.get("goal", CONQUER.id)].id,
        dials=tuple((str(name), str(value)) for name, value in raw.get("dials", [])),
        chaos=int(raw.get("chaos", 0)),
        ally_gifts=chosen(raw.get("ally_gifts", [])),
    )
