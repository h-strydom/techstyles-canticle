"""Rolls the five battles of a run from a seed, each weighing more than the one before.

Every battle is a roll of the Grand Melee. A run adds a rule that takes a possibility to some, and makes the first
enemy of the last one the boss.
"""

import random
from collections.abc import Sequence
from dataclasses import replace

from crucible.melee.curses import chosen
from crucible.melee.model import Enemy, Rolled, Setup, Side
from crucible.melee.pool import Modifier, Opponent
from crucible.melee.roll import NothingToOfferError, roll
from crucible.melee.worth import worth
from crucible.run.prices import Boss, Rung
from crucible.run.rules import Rules, fits_boss, missing, possibilities
from crucible.run.suits import suits

DIFFICULTY = "moderate"  # at which a run is shown first; the player changes it before he starts


def _computers(found: Rolled) -> list[str]:
    return [each.civ for each in found.enemies] + ([found.ally] if found.ally else [])


def _ruled(found: Rolled, rules: Sequence[Modifier], seen: dict[str, Opponent], rng: random.Random) -> Rolled | None:
    """Add one rule that suits the map and that every computer player was seen with, or give None."""
    fit = [each for each in rules if suits(each, found) and all(each.id in seen[c].seen for c in _computers(found))]
    if not fit:
        return None
    return replace(found, globals=(*found.globals, chosen(rng.choice(fit))))


def _bossed(found: Rolled, rules: Rules, seen: dict[str, Opponent], rng: random.Random) -> tuple[Rolled, Boss] | None:
    """Make an enemy who fits the boss, and put him first. The others hold with him."""
    if found.side is not Side.ALONE or len(found.enemies) == 1:
        return None
    able = [
        (boss, enemy)
        for boss in rules.run.bosses
        for enemy in found.enemies
        if fits_boss(seen[enemy.civ], boss, rules.pool) and all(boss.goal in seen[c].seen for c in _computers(found))
    ]
    if not able:
        return None
    boss, his = rng.choice(able)
    curse = next(each for each in rules.pool.modifiers if each.id == boss.curse)
    own = (chosen(curse), *(each for each in his.curses if each.id != boss.curse))
    others = tuple(each for each in found.enemies if each is not his)
    return replace(found, enemies=(Enemy(his.civ, own), *others), goal=boss.goal), boss


def _candidates(rules: Rules, rung: Rung, number: int, used: set[str], rng: random.Random) -> list[tuple[Rolled, str]]:
    seen = {each.civ: each for each in rules.pool.opponents}
    free = [each for each in possibilities(rules.pool) if each.id not in used]
    found: list[tuple[Rolled, str]] = []
    for _ in range(rules.run.tries):
        setup = Setup(rng.randrange(1, 10**9), DIFFICULTY, rung.potential, number, rng.choice(rung.players))
        battle: Rolled | None = roll(rules.pool, rules.prices, setup)
        boss = ""
        if rung.boss:
            made = _bossed(battle, rules, seen, rng)
            battle, boss = (made[0], made[1].id) if made else (None, "")
        if battle and rung.rule:
            battle = _ruled(battle, free, seen, rng)
        if battle:
            found.append((battle, boss))
    return found


def _unfilled(rung: Rung) -> str:
    """Say why no roll gave a battle of this kind."""
    lack = ["an enemy who can be the boss, with every computer player seen with his goal"] if rung.boss else []
    lack += ["a rule that suits the map and that every computer player was seen with"] if rung.rule else []
    return f"no roll had {' and '.join(lack)}" if lack else "nothing could be rolled"


def deal(rules: Rules, seed: int) -> tuple[tuple[Rolled, ...], str]:
    """Give the battles of a run, the last one with the boss, and the boss.

    Raises:
        NothingToOfferError: too little was seen to fill a run. The message says what is missing.
    """
    if lack := missing(rules):
        raise NothingToOfferError(" ".join(lack))
    rng = random.Random(f"{seed}:run")
    battles: list[Rolled] = []
    used: set[str] = set()
    boss, least = "", 0.0
    for number, rung in enumerate(rules.run.rungs, start=1):
        fit = sorted(
            (
                (worth(battle, rules.prices), place, battle, name)
                for place, (battle, name) in enumerate(_candidates(rules, rung, number, used, rng))
            ),
        )
        if not fit:
            raise NothingToOfferError(f"Battle {number} of a run cannot be filled: {_unfilled(rung)}.")
        rising = [each for each in fit if each[0] >= least]
        if not rising:
            raise NothingToOfferError(f"Battle {number} of a run cannot be made to weigh more than the one before.")
        # One of the lighter third, so that there is room for those that follow.
        value, _, battle, name = rng.choice(rising[: max(1, len(rising) // 3)])
        battles.append(battle)
        used |= {each.id for each in battle.globals}
        boss, least = name or boss, value * rules.run.rise
    return tuple(battles), boss
