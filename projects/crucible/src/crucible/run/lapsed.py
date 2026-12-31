"""What of a stored battle is still offered. A proof can lapse after a run was rolled, and the run must go on.

The stored battle stays as it was shown, so the pay stays too. What takes the place of something follows from the
seed, so asking again gives the same and is no new roll.
"""

import random
from collections.abc import Collection, Sequence
from dataclasses import dataclass, replace

from crucible.goals import CONQUER
from crucible.melee.model import Chosen, Rolled
from crucible.melee.pool import Modifier, Opponent, Pool


class LapsedError(Exception):
    """Too few civilizations are offered any more to play this battle."""


@dataclass(frozen=True)
class Changes:
    """What differs from the battle as it was shown."""

    left_out: tuple[str, ...] = ()  # names of modifiers and goals
    stood_in: tuple[tuple[str, str], ...] = ()  # (civilization that lapsed, the one in its place)


def _lacks(opponent: Opponent, wanted: Sequence[str]) -> int:
    return sum(each not in opponent.seen for each in wanted)


def _stand_ins(
    found: Rolled, pool: Pool, seed: str, fitting: Collection[str]
) -> tuple[Rolled, tuple[tuple[str, str], ...]]:
    offered = {each.civ: each for each in pool.opponents}
    taken = {each.civ for each in found.enemies} | {found.ally}
    stood: list[tuple[str, str]] = []

    def standing(civ: str, own: Sequence[Chosen]) -> str:
        if civ in offered:
            return civ
        free = sorted((offered.keys() & set(fitting)) - taken)  # one of the theme
        if not free:
            raise LapsedError(f"{civ} is not offered any more and no other civilization can stand in.")
        wanted = [found.goal, *(each.id for each in (*found.globals, *own))]
        wanted = [each for each in wanted if each != CONQUER.id]
        least = min(_lacks(offered[each], wanted) for each in free)
        best = [each for each in free if _lacks(offered[each], wanted) == least]
        chosen = random.Random(f"{seed}:stand-in:{civ}").choice(best)
        taken.add(chosen)
        stood.append((civ, chosen))
        return chosen

    enemies = tuple(replace(each, civ=standing(each.civ, each.curses)) for each in found.enemies)
    ally = standing(found.ally, ()) if found.ally else ""
    return replace(found, enemies=enemies, ally=ally), tuple(stood)


def adjusted(found: Rolled, pool: Pool, seed: str, fitting: Collection[str]) -> tuple[Rolled, Changes]:
    """Give the battle with only what is offered today.

    Raises:
        LapsedError: a civilization lapsed and none is left to take its place.
    """
    found, stood = _stand_ins(found, pool, seed, fitting)
    known: dict[str, Modifier] = {each.id: each for each in pool.modifiers}
    seen = {each.civ: each.seen for each in pool.opponents}
    computers = [each.civ for each in found.enemies] + ([found.ally] if found.ally else [])
    left: list[str] = []

    def kept(chosen: Sequence[Chosen], civs: Sequence[str]) -> tuple[Chosen, ...]:
        able: list[Chosen] = []
        for each in chosen:
            modifier = known.get(each.id)
            if modifier is None or any(each.id not in seen[civ] for civ in civs):
                left.append(each.name)
                continue
            level = min(each.level, modifier.levels) if modifier.levels else each.level
            able.append(replace(each, level=level))
        return tuple(able)

    goal = found.goal
    offered_goal = any(each.id == goal for each in pool.goals) and all(goal in seen[civ] for civ in computers)
    if goal != CONQUER.id and not offered_goal:
        left.append(goal)
        goal = CONQUER.id
    battle = replace(
        found,
        goal=goal,
        globals=kept(found.globals, computers),
        boons=kept(found.boons, ()),
        enemies=tuple(replace(each, curses=kept(each.curses, (each.civ,))) for each in found.enemies),
    )
    return battle, Changes(tuple(dict.fromkeys(left)), stood)
