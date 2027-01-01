"""Rolls a battle from a seed. The same seed, pool, prices and setup give the same battle."""

import math
import random
from collections.abc import Mapping, Sequence
from dataclasses import replace

from crucible.civs.model import Proof
from crucible.goals import CONQUER
from crucible.melee.curses import chosen, spend
from crucible.melee.model import Enemy, Kind, Rolled, Setup, Side
from crucible.melee.pool import Modifier, Opponent, Pool
from crucible.melee.prices import DIFFICULTIES, Prices

# The fewest players of each way to take sides: you and one enemy, three for all against all, two on two.
LEAST = {Side.ALONE: 2, Side.APART: 3, Side.ALLY: 4}


class NothingToOfferError(Exception):
    """No enemy was seen playing yet, so no battle can be rolled."""


def _weighed(weights: Mapping[str, int], rng: random.Random) -> str:
    return rng.choices(list(weights), list(weights.values()))[0]


def _sides(prices: Prices, opponents: int, asked: int, rng: random.Random) -> tuple[int, Side]:
    """Pick how many play, unless asked for, and on which sides. No more than there are civilizations for."""
    counts = {key: weight for key, weight in prices.players.items() if int(key) <= opponents + 1}
    if asked and str(asked) not in counts:
        raise NothingToOfferError(f"No battle of {asked} players can be rolled.")
    players = asked or int(_weighed(counts, rng))
    fits = {key: weight for key, weight in prices.sides.items() if players >= LEAST[Side(key)]}
    return players, Side(_weighed(fits, rng))


def _some(modifiers: Sequence[Modifier], counts: Mapping[str, int], rng: random.Random) -> list[Modifier]:
    return rng.sample(modifiers, min(int(_weighed(counts, rng)), len(modifiers)))


def _curse_points(prices: Prices, potential: int, together: int, rng: random.Random) -> int:
    """Roll what the curses of one enemy may cost. Enemies who hold together share it by the root of their number."""
    points = prices.curse_points * rng.random() + prices.potential_points * potential
    return round(points / math.sqrt(together))


def _as_seen(curse: Modifier, seen: Proof | None) -> Modifier:
    if seen is None or 0 < curse.levels <= seen.level:
        return curse
    return replace(curse, levels=seen.level)


def _enemies(civs: Sequence[Opponent], pool: Pool, budgets: Sequence[int], rng: random.Random) -> tuple[Enemy, ...]:
    curses = [each for each in pool.modifiers if each.kind is Kind.CURSE]
    return tuple(
        Enemy(found.civ, spend([_as_seen(c, found.seen[c.id]) for c in curses if c.id in found.seen], points, rng))
        for found, points in zip(civs, budgets, strict=True)
    )


def _goal(pool: Pool, computers: Sequence[Opponent], rng: random.Random) -> str:
    """Pick the goal among those that every computer player was seen with. Without another one, nothing is drawn."""
    fit = [each.id for each in pool.goals if all(each.id in c.seen for c in computers)]
    return rng.choice([CONQUER.id, *fit]) if fit else CONQUER.id


def roll(pool: Pool, prices: Prices, setup: Setup) -> Rolled:
    """Roll one battle.

    Raises:
        NothingToOfferError: the pool has no civilization for an enemy, or not enough for the players asked for.
        ValueError: there is no such difficulty or Potential.
    """
    if setup.difficulty not in DIFFICULTIES or setup.potential < 0:
        raise ValueError(f"No difficulty {setup.difficulty} with Potential {setup.potential}.")
    if not pool.opponents:
        raise NothingToOfferError("No enemy was seen playing yet.")
    rng = random.Random(setup.seed)
    players, side = _sides(prices, len(pool.opponents), setup.players, rng)
    civs = rng.sample(pool.opponents, players - 1)
    ally = civs.pop() if side is Side.ALLY else None
    together = 1 if side is Side.APART else len(civs)
    budgets = [_curse_points(prices, setup.potential, together, rng) for _ in civs]
    enemies = _enemies(civs, pool, budgets, rng)
    computers = [*civs, *([ally] if ally else [])]
    # A Global is for every computer player, so each of them must have been seen with it. One that takes a
    # possibility is for the Crucible alone: the Grand Melee never takes something from you.
    fit_all = [
        each
        for each in pool.modifiers
        if each.kind is Kind.GLOBAL and not each.plan and all(each.id in c.seen for c in computers)
    ]
    boons = [each for each in pool.modifiers if each.kind is Kind.BOON and not each.wild]
    return Rolled(
        number=setup.number,
        seed=setup.seed,
        difficulty=setup.difficulty,
        potential=setup.potential,
        side=side,
        enemies=enemies,
        ally=ally.civ if ally else "",
        globals=tuple(chosen(each) for each in _some(fit_all, prices.globals, rng)),
        boons=tuple(chosen(each) for each in _some(boons, prices.boons, rng)),
        goal=_goal(pool, computers, rng),
    )
