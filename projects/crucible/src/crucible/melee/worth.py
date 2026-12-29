"""How hard a battle is, as one number, and what of that the screen may say before the battle.

The worth is the difficulty's factor times the points against you, made smaller by what helps you. Rewards follow the
worth alone, so a battle that is easy to roll never pays like a hard one. No time goes into it.
"""

from dataclasses import dataclass
from enum import Enum

from crucible.goals import CONQUER, GOALS
from crucible.melee.model import Rolled, Side
from crucible.melee.prices import Prices


class Step(Enum):
    """The five steps of the estimate."""

    MODEST = "Modest"
    FAIR = "Fair"
    GOOD = "Good"
    GENEROUS = "Generous"
    RICH = "Rich"


@dataclass(frozen=True)
class Estimate:
    """What the screen says before a battle: a step and reasons, never a figure."""

    step: Step
    raised: tuple[str, ...]
    lowered: tuple[str, ...]


def _enemies(rolled: Rolled, prices: Prices) -> float:
    """The strongest enemy counts in full; each further one more if they hold together, less if they fight too."""
    each = sorted((prices.enemy + sum(c.points for c in e.curses) for e in rolled.enemies), reverse=True)
    after = prices.next_enemy["apart" if rolled.side is Side.APART else "together"]
    return each[0] + after * sum(each[1:])


def worth(rolled: Rolled, prices: Prices) -> float:
    """Weigh a battle."""
    against = _enemies(rolled, prices) + sum(g.points for g in rolled.globals if g.points > 0)
    help_ = sum(b.points for b in rolled.boons) - sum(g.points for g in rolled.globals if g.points < 0)
    help_ += prices.ally if rolled.ally else 0
    value = prices.levels[rolled.difficulty] * against * 100 / (100 + help_)
    return value * prices.goals[rolled.goal] / 100


def _counted(number: int, one: str, many: str) -> str:
    return f"{number} {one if number == 1 else many}"


def _reasons(rolled: Rolled, prices: Prices) -> tuple[list[str], list[str]]:
    raised: list[str] = []
    lowered: list[str] = []
    factor = prices.levels[rolled.difficulty]
    if factor != prices.levels["moderate"]:
        (raised if factor > prices.levels["moderate"] else lowered).append(f"{rolled.difficulty.title()} difficulty")
    (raised if len(rolled.enemies) > 1 else lowered).append(_counted(len(rolled.enemies), "enemy", "enemies"))
    if curses := sum(len(e.curses) for e in rolled.enemies):
        raised.append(_counted(curses, "curse", "curses"))
    for each in rolled.globals:
        if each.points:
            (raised if each.points > 0 else lowered).append(each.name)
    if rolled.boons:
        lowered.append(_counted(len(rolled.boons), "boon", "boons"))
    if rolled.ally:
        lowered.append("your ally")
    if prices.goals[rolled.goal] != prices.goals[CONQUER.id]:
        (raised if prices.goals[rolled.goal] > prices.goals[CONQUER.id] else lowered).append(GOALS[rolled.goal].name)
    return raised, lowered


def estimate(rolled: Rolled, prices: Prices) -> Estimate:
    """Say what a win is about worth, and why."""
    value = worth(rolled, prices)
    step = list(Step)[sum(value >= start for start in prices.steps)]
    raised, lowered = _reasons(rolled, prices)
    return Estimate(step, tuple(raised), tuple(lowered))
