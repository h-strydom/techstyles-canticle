"""Rolls the five battles of a run from a seed: one theme, and each battle weighing more than the one before."""

import random
from collections.abc import Sequence
from dataclasses import replace

from crucible.goals import CONQUER
from crucible.melee import field_map
from crucible.melee.curses import chosen
from crucible.melee.model import Enemy, Kind, Rolled, Side
from crucible.melee.pool import Opponent
from crucible.melee.roll import NothingToOfferError
from crucible.melee.worth import worth
from crucible.melee.yours import Yours
from crucible.run.made import FAILURES
from crucible.run.rules import Rules, can_lead, enemies, known, lacking, missing, needed
from crucible.run.suits import suits
from crucible.run.themes import Curse, Theme

DIFFICULTY = "moderate"  # at which a run is shown first; the player changes it before he starts


def _merged(curses: Sequence[Curse]) -> list[Curse]:
    """Give each curse once, at its highest level."""
    levels: dict[str, int] = {}
    for each in curses:
        levels[each.id] = max(each.level, levels.get(each.id, 0))
    return [Curse(key, level) for key, level in levels.items()]


def _enemy(rules: Rules, civ: str, curses: Sequence[Curse]) -> Enemy:
    offered = known(rules.pool)
    mine = [chosen(offered[c.id], c.level) for c in _merged(curses) if offered[c.id].kind is Kind.CURSE]
    return Enemy(civ, tuple(mine))


def _goals(rules: Rules, computers: Sequence[Opponent]) -> list[str]:
    return [CONQUER.id, *(each.id for each in rules.pool.goals if all(each.id in c.seen for c in computers))]


def _computers(rules: Rules, theme: Theme, place: int, rng: random.Random) -> list[Opponent]:
    """Pick the enemies of one battle. In the last one the first of them is the boss."""
    rung = rules.run.rungs[place]
    able = enemies(rules, theme, place)
    if rung.boss:  # everyone in it has the boss's goal
        able = [each for each in able if theme.boss.goal in each.seen]
    count = rng.choice([each for each in rung.players if each - 1 <= len(able)]) - 1
    if not rung.boss:
        return rng.sample(able, count)
    leader = rng.choice([each for each in able if can_lead(theme, each)])
    return [leader, *rng.sample([each for each in able if each is not leader], count - 1)]


def _battle(rules: Rules, theme: Theme, place: int, rng: random.Random) -> Rolled:
    rung = rules.run.rungs[place]
    computers = _computers(rules, theme, place, rng)
    wanted = needed(theme, place)
    goal = theme.boss.goal if rung.boss else rng.choice(_goals(rules, computers))
    opposed = [
        _enemy(rules, each.civ, (*wanted, *(theme.boss.curses if rung.boss and number == 0 else ())))
        for number, each in enumerate(computers)
    ]
    offered = known(rules.pool)
    return Rolled(
        number=place + 1,
        seed=rng.randrange(1, 10**9),
        difficulty=DIFFICULTY,
        potential=rung.potential,
        side=Side.ALONE,
        enemies=tuple(opposed),
        globals=tuple(chosen(offered[c.id]) for c in wanted if offered[c.id].kind is Kind.GLOBAL),
        goal=goal,
        dials=tuple((name, rng.choice(values)) for name, values in theme.dials.items()),
    )


def fits(rules: Rules, found: Rolled) -> bool:
    """Say whether every rule of the battle means something on its map."""
    offered = known(rules.pool)
    return all(suits(offered[each.id], found) for each in found.globals if offered[each.id].plan)


MOST_OF_A_MAP = 3  # in a deal: as many as Home Ground asks for. A swap that the player buys is not limited.


def map_of(found: Rolled) -> str:
    """Name the map of a battle."""
    return field_map.spec(found).archetype


def breaks(battles: Sequence[Rolled], place: int, name: str) -> tuple[bool, bool]:
    """Say how much the map `name` at `place` would go against the others of the run, the worse first.

    A map comes at most `MOST_OF_A_MAP` times, and not twice in a row where another is possible.
    """
    others = [map_of(each) for number, each in enumerate(battles) if number != place]
    beside = {map_of(battles[number]) for number in (place - 1, place + 1) if 0 <= number < len(battles)}
    return others.count(name) >= MOST_OF_A_MAP, name in beside


def keeping_maps(battles: Sequence[Rolled], place: int, found: Sequence[Rolled]) -> list[Rolled]:
    """Give those of `found` whose maps go least against the others. A theme may leave one map only."""
    ranked = [(breaks(battles, place, map_of(each)), each) for each in found]
    least = min((rank for rank, _ in ranked), default=None)
    return [each for rank, each in ranked if rank == least]


def _themed(rules: Rules, theme: Theme, rng: random.Random) -> tuple[Rolled, ...] | None:
    """Give the battles of one theme, or None when they cannot be made to rise."""
    battles: list[Rolled] = []
    least = 0.0
    for place in range(len(rules.run.rungs)):
        rolled = [_battle(rules, theme, place, rng) for _ in range(rules.run.tries)]
        rising = sorted(
            (value, number, each)
            for number, each in enumerate(rolled)
            if (value := worth(each, rules.prices)) >= least and fits(rules, each)
        )
        if not rising:
            return None
        # One of the lighter third, so that there is room for those that follow.
        kept = keeping_maps(battles, place, [each for _, _, each in rising])
        rising = [each for each in rising if each[2] in kept]
        while True:
            picked = rng.choice(rising[: max(1, len(rising) // 3)])
            if not fault(rules, picked[2], Yours()):
                break
            rising.remove(picked)
            if not rising:
                return None
        value, _, found = picked
        battles.append(found)
        least = value * rules.run.rise
    return tuple(battles)


def fault(rules: Rules, found: Rolled, mine: Yours) -> str:
    """Say why this battle cannot be put into the game, or nothing."""
    try:
        rules.build(found, rules.pool, mine)
    except FAILURES as problem:
        return str(problem)
    return ""


def anew(rules: Rules, theme: Theme, old: Rolled, stage: int, seed: int) -> list[Rolled]:
    """Give other battles for one place of a run, those that weigh nearest to the old one first."""
    rng = random.Random(f"{seed}:anew:{stage}")
    found = [_battle(rules, theme, stage, rng) for _ in range(rules.run.tries)]
    fitting = [replace(each, difficulty=old.difficulty) for each in found if fits(rules, each)]
    weight = worth(old, rules.prices)
    return sorted(fitting, key=lambda each: abs(worth(each, rules.prices) - weight))


def deal(rules: Rules, seed: int) -> tuple[Theme, tuple[Rolled, ...]]:
    """Give the theme of a run and its battles, the last one with the boss.

    Raises:
        NothingToOfferError: too little was seen to fill a run. The message says what is missing.
    """
    if lack := missing(rules):
        raise NothingToOfferError(" ".join(lack))
    rng = random.Random(f"{seed}:run")
    able = [each for each in rules.themes if not lacking(rules, each)]
    for theme in rng.sample(able, len(able)):
        if battles := _themed(rules, theme, rng):
            return theme, battles
    raise NothingToOfferError("No theme can be made to weigh more from one battle to the next.")
