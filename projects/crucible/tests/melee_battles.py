"""Battles for the tests of the Grand Melee."""

from dataclasses import replace
from pathlib import Path

from crucible.melee import pool, prices
from crucible.melee.model import Chosen, Enemy, Rolled, Side

POOL_FILE = Path(__file__).parent / "data" / "melee_pool.json"
POOL = pool.load(POOL_FILE)
LIVE = replace(POOL, test=False)  # the same data, as if a match had shown it
PRICES = prices.load()


def curse(points: int = 20) -> Chosen:
    return Chosen("war_drums", "War drums", 1, points)


def boon(points: int = 20) -> Chosen:
    return Chosen("deep_pockets", "Deep pockets", 1, points)


def battle(
    enemies: int = 1, side: Side = Side.ALONE, difficulty: str = "moderate", number: int = 1, seed: int = 7
) -> Rolled:
    return Rolled(number, seed, difficulty, 0, side, tuple(Enemy(f"Civ {n}") for n in range(enemies)))
