"""Rolls many battles and shows what they pay, so that a person can see whether it makes sense."""

import random
import statistics
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from crucible.melee.model import Rolled, Setup, Side
from crucible.melee.pay import Reward, lost, won
from crucible.melee.pool import Pool
from crucible.melee.prices import DIFFICULTIES, Prices
from crucible.melee.roll import roll
from crucible.melee.worth import Step, estimate, worth

HEADER = "enemies side   difficulty battles curses  step (from to)        win Glory      loss Glory  Crowns"


@dataclass(frozen=True)
class Line:
    """One rolled battle and what it would pay."""

    rolled: Rolled
    worth: float
    step: Step
    win: tuple[Reward, ...]
    loss: tuple[Reward, ...]


def lines(pool: Pool, prices: Prices, count: int, potential: int, seed: int) -> list[Line]:
    """Roll battles at every difficulty. A loss is a good one: all enemies but one fell, and that one half."""
    rng = random.Random(seed)
    found: list[Line] = []
    for _ in range(count):
        rolled = roll(pool, prices, Setup(rng.randrange(1, 10**9), rng.choice(DIFFICULTIES), potential))
        others = len(rolled.enemies) - 1
        loss = lost(rolled, prices, broken=(*[1.0] * others, 0.5), defeated=(*[True] * others, False))
        said = estimate(rolled, prices)
        found.append(Line(rolled, worth(rolled, prices), said.step, tuple(won(rolled, prices)), tuple(loss)))
    return found


def _amount(rewards: Iterable[Reward], kind: str) -> int:
    return sum(each.amount for each in rewards if each.kind == kind)


def _span(values: Sequence[int]) -> str:
    return f"{min(values)}-{round(statistics.median(values))}-{max(values)}"


def _row(key: tuple[int, Side, str], group: Sequence[Line]) -> str:
    enemies, side, difficulty = key
    curses = statistics.mean(sum(len(e.curses) for e in line.rolled.enemies) for line in group)
    steps = sorted((line.step for line in group), key=list(Step).index)
    wins = _span([_amount(line.win, "glory") for line in group])
    losses = _span([_amount(line.loss, "glory") for line in group])
    crowns = statistics.mean(_amount(line.win, "crowns") for line in group)
    return (
        f"{enemies:7} {side.value:6} {difficulty:10} {len(group):7} {curses:6.1f}  "
        f"{steps[0].value:>8} to {steps[-1].value:8}  {wins:>13}  {losses:>12}  {crowns:6.1f}"
    )


def table(found: Sequence[Line]) -> list[str]:
    """Put alike battles in one row: fewest, middle and most."""
    groups: defaultdict[tuple[int, Side, str], list[Line]] = defaultdict(list)
    for line in found:
        groups[len(line.rolled.enemies), line.rolled.side, line.rolled.difficulty].append(line)
    order = sorted(groups, key=lambda key: (key[0], key[1].value, DIFFICULTIES.index(key[2])))
    return [HEADER, *(_row(key, groups[key]) for key in order)]
