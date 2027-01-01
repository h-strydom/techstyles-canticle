"""How hard a battle is, as one number.

The worth is the difficulty's factor times the points against you, made smaller by what helps you. Rewards follow the
worth alone, so a battle that is easy to roll never pays like a hard one. No time goes into it.
"""

from crucible.melee.model import Rolled, Side
from crucible.melee.prices import Prices


def _enemies(rolled: Rolled, prices: Prices) -> float:
    """The strongest enemy counts in full; each further one more if they hold together, less if they fight too."""
    each = sorted((prices.enemy + sum(c.points for c in e.curses) for e in rolled.enemies), reverse=True)
    after = prices.next_enemy["apart" if rolled.side is Side.APART else "together"]
    return each[0] + after * sum(each[1:])


def percent(rolled: Rolled, prices: Prices) -> int:
    """Say what a battle pays next to a duel on Hard with nothing for or against you, in steps of five percent."""
    return max(5, 5 * round(worth(rolled, prices) / prices.enemy * 20))


def worth(rolled: Rolled, prices: Prices) -> float:
    """Weigh a battle."""
    against = _enemies(rolled, prices) + sum(g.points for g in rolled.globals if g.points > 0)
    help_ = sum(b.points for b in rolled.boons) - sum(g.points for g in rolled.globals if g.points < 0)
    help_ += prices.ally if rolled.ally else 0
    value = prices.levels[rolled.difficulty] * against * 100 / (100 + help_)
    return value * prices.goals[rolled.goal] / 100
