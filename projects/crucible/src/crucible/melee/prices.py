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
    steps: tuple[int, ...]  # the worth from which each next step of the estimate starts
    glory: float  # per point of worth, as are shards
    shards: float
    region_chance: float  # of each Shard that a win pays, to count for any civilization of the region instead
    unlock_cost: int  # Shards for one more civilization
    crown_every: int  # points of worth for one Crown
    item_every: int  # points of worth for a sure item, up to item_most
    item_most: float
    loss_share: float  # of the Glory of a win, if all enemies fell; less broken pays less than its part of it
    loss_share_duel: float  # the same in a duel
    loss_from: float  # a loss pays nothing while the broken parts of all enemies add up to less
    fell_from: float  # of a defeated enemy you broke so much yourself; with half or more, nobody else did most of it
    potential_from: str  # the easiest difficulty on which a win opens the next step of Potential
    wins_for_a_run: int
    players: Mapping[str, int]  # weights of rolls, as are sides, globals and boons
    sides: Mapping[str, int]
    curse_points: int  # the most that the curses of one enemy cost at Potential 0
    potential_points: int  # what each level of Potential adds to it
    globals: Mapping[str, int]
    boons: Mapping[str, int]
    goals: Mapping[str, int]  # percent of the worth of the same battle with Conquer


def load(path: Path = FILE) -> Prices:
    """Read the prices."""
    raw = cast("dict[str, object]", json.loads(path.read_text(encoding="utf-8")))
    values = {each.name: raw[each.name] for each in fields(Prices)}
    values["steps"] = tuple(cast("list[int]", values["steps"]))
    return Prices(**values)  # pyright: ignore[reportArgumentType] the names are those of the class
