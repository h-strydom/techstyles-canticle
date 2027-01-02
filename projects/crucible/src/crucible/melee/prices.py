"""What things are worth and how often they are rolled, from `data/prices.json`. All of it is a guess so far."""

import json
from collections.abc import Mapping
from dataclasses import dataclass, fields
from pathlib import Path
from typing import cast

FILE = Path(__file__).parent / "data" / "prices.json"
DIFFICULTIES = ("easiest", "standard", "moderate", "hard", "hardest", "extreme")  # the levels of the game


@dataclass(frozen=True)
class Prices:
    """One number or table for each name of the data file. Points are what a battle is weighed in."""

    guess: str
    levels: Mapping[str, float]  # what each difficulty of the game multiplies the worth by
    enemy: int  # points of an enemy without a curse
    next_enemy: Mapping[str, float]  # how much each enemy after the strongest counts, "together" or "apart"
    ally: int  # points of help that an ally is
    draw: Mapping[str, int]  # weights of what a fallen enemy pays: glory, shards, item
    item_per_potential: int  # what each level of Potential adds to the weight of an item
    win_sure: Mapping[str, int]  # weights of the first draw on top of a win: shards, item
    item_certain_after: int  # wins without an item, after which the next win surely brings one
    glory: float  # of one draw, per point of worth for each enemy, as are shards
    shards: float
    region_chance: float  # of each Shard that a win pays, to count for any civilization of the region instead
    unlock_cost: int  # Shards for one more civilization
    potential_opens: Mapping[str, int]  # steps of Potential that a win at the highest one opens, by difficulty
    chaos_every: int  # steps of open Potential for each step of Chaos
    chaos_swing: float  # how far each step of Chaos moves the points of a computer player, up or down, as a share
    chaos_most_swing: float
    ally_share: float  # points of the ally, next to those of one enemy
    wins_for_a_run: int
    players: Mapping[str, int]  # weights of rolls, as are sides, globals and boons
    sides: Mapping[str, int]
    curse_points: int  # the most that the curses of one enemy cost at Potential 0
    potential_points: int  # what each level of Potential adds to it
    globals: Mapping[str, int]
    boons: Mapping[str, int]
    steps: Mapping[str, int]  # of a Global that has them, such as Lightning
    goal_weights: Mapping[str, int]
    goals: Mapping[str, int]  # percent of the worth of the same battle with Conquer


def load(path: Path = FILE) -> Prices:
    """Read the prices."""
    raw = cast("dict[str, object]", json.loads(path.read_text(encoding="utf-8")))
    values = {each.name: raw[each.name] for each in fields(Prices)}
    return Prices(**values)  # pyright: ignore[reportArgumentType] the names are those of the class
