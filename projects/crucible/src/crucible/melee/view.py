"""A rolled battle as the screen may see it. It never holds points or a figure of the pay: an estimate only."""

from dataclasses import dataclass

from crucible.melee.model import Chosen, Rolled
from crucible.melee.prices import Prices
from crucible.melee.worth import Estimate, estimate


@dataclass(frozen=True)
class Card:
    """A modifier on a card."""

    id: str
    name: str
    level: int


@dataclass(frozen=True)
class Opponent:
    """One enemy and its curses."""

    civ: str
    curses: tuple[Card, ...]


@dataclass(frozen=True)
class View:
    """The battle before it is played."""

    difficulty: str
    potential: int
    side: str
    enemies: tuple[Opponent, ...]
    ally: str
    globals: tuple[Card, ...]
    boons: tuple[Card, ...]
    estimate: Estimate
    goal: str


def _cards(chosen: tuple[Chosen, ...]) -> tuple[Card, ...]:
    return tuple(Card(each.id, each.name, each.level) for each in chosen)


def view(rolled: Rolled, prices: Prices) -> View:
    """Show a battle."""
    return View(
        difficulty=rolled.difficulty,
        potential=rolled.potential,
        side=rolled.side.value,
        enemies=tuple(Opponent(each.civ, _cards(each.curses)) for each in rolled.enemies),
        ally=rolled.ally,
        globals=_cards(rolled.globals),
        boons=_cards(rolled.boons),
        estimate=estimate(rolled, prices),
        goal=rolled.goal,
    )
