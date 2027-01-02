"""Rolls a battle from a seed. The same seed, pool, prices and setup give the same battle.

Potential is what each computer player has to spend, the ally too. Chaos is how far that swings, and how many Globals
and Boons can come.
"""

import math
import random
from collections.abc import Mapping, Sequence
from dataclasses import replace

from crucible.civs.model import Proof
from crucible.goals import CONQUER
from crucible.melee.curses import chosen, spend
from crucible.melee.model import Chosen, Enemy, Kind, Rolled, Setup, Side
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


def _some(modifiers: Sequence[Modifier], counts: Mapping[str, int], chaos: int, rng: random.Random) -> list[Modifier]:
    """Pick some. Each step of Chaos lets one more come. The order stays, so more of it only adds."""
    weighed, more = int(_weighed(counts, rng)), rng.random()
    mixed = rng.sample(modifiers, len(modifiers))
    return mixed[: weighed + int(more * (chaos + 1))]


def _points(prices: Prices, setup: Setup, together: int, rng: random.Random) -> float:
    """Roll what the modifiers of one computer player may cost. Enemies who hold together share it by the root of
    their number. Chaos moves it up or down, as often one way as the other.
    """
    points = prices.curse_points * rng.random() + prices.potential_points * setup.potential
    swing = min(prices.chaos_most_swing, prices.chaos_swing * setup.chaos)
    return points * (1 + swing * rng.uniform(-1, 1)) / math.sqrt(together)


def _as_seen(curse: Modifier, seen: Proof | None) -> Modifier:
    if seen is None or 0 < curse.levels <= seen.level:
        return curse
    return replace(curse, levels=seen.level)


def _gets(found: Opponent, pool: Pool, points: float, rng: random.Random) -> tuple[Chosen, ...]:
    """Spend the points of a computer player on what it was seen playing with."""
    curses = [each for each in pool.modifiers if each.kind is Kind.CURSE and each.id in found.seen]
    return spend([_as_seen(each, found.seen[each.id]) for each in curses], round(points), rng)


def _goal(pool: Pool, prices: Prices, computers: Sequence[Opponent], rng: random.Random) -> str:
    """Pick the goal by weight among those that every computer player was seen with."""
    fit = [each.id for each in pool.goals if all(each.id in c.seen for c in computers)]
    return _weighed({name: prices.goal_weights[name] for name in (CONQUER.id, *fit)}, rng)


def _stepped(each: Modifier, prices: Prices, rng: random.Random) -> Chosen:
    """Give a Global, at a step of it if it has steps."""
    if not each.steps:
        return chosen(each)
    return chosen(
        each, int(_weighed({step: prices.steps[step] for step in map(str, range(1, len(each.steps) + 1))}, rng))
    )


def roll(pool: Pool, prices: Prices, setup: Setup) -> Rolled:
    """Roll one battle.

    Raises:
        NothingToOfferError: the pool has no civilization for an enemy, or not enough for the players asked for.
        ValueError: there is no such difficulty or Potential.
    """
    if setup.difficulty not in DIFFICULTIES or setup.potential < 0 or setup.chaos < 0:
        raise ValueError(f"No difficulty {setup.difficulty}, Potential {setup.potential} and Chaos {setup.chaos}.")
    if not pool.opponents:
        raise NothingToOfferError("No enemy was seen playing yet.")
    rng = random.Random(setup.seed)
    players, side = _sides(prices, len(pool.opponents), setup.players, rng)
    civs = rng.sample(pool.opponents, players - 1)
    ally = civs.pop() if side is Side.ALLY else None
    together = 1 if side is Side.APART else len(civs)

    def own(what: str) -> random.Random:  # so that another Potential or Chaos changes nothing else of the battle
        return random.Random(f"{setup.seed}:{what}")

    def gets(each: Opponent, share: float = 1) -> tuple[Chosen, ...]:
        rng = own(f"gets:{each.civ}")
        return _gets(each, pool, share * _points(prices, setup, together, rng), rng)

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
        enemies=tuple(Enemy(each.civ, gets(each)) for each in civs),
        ally=ally.civ if ally else "",
        globals=tuple(
            _stepped(each, prices, own(each.id)) for each in _some(fit_all, prices.globals, setup.chaos, own("globals"))
        ),
        boons=tuple(chosen(each) for each in _some(boons, prices.boons, setup.chaos, own("boons"))),
        goal=_goal(pool, prices, computers, own("goal")),
        chaos=setup.chaos,
        ally_gifts=gets(ally, prices.ally_share) if ally else (),
    )
