"""Puts a rolled battle into the words of the screen."""

from typing import final

from crucible.civs import words as civ_words
from crucible.civs.load import BadDataError, load
from crucible.civs.model import Piece
from crucible.maps.archetypes import ARCHETYPES
from crucible.maps.dials import words as dial_words
from crucible.melee import field_map
from crucible.melee.model import Chosen, Rolled, Side
from crucible.melee.pool import Pool
from crucible.melee.prices import Prices
from crucible.melee.worth import estimate, worth
from crucible.screen.values import Board, Goal, Modifier, Much, Reward, RewardKind, Seat

# The only goal that a battle can be written with so far.
CONQUER = Goal("Conquer", "Defeat every enemy", "conquest")
A_LOT, PLAINLY = 30, 20  # points from which a modifier moves the reward "a lot", and from which plainly
UNSAID = "What it does is not written yet."
UNMEASURED = "A loss is not measured yet, so it pays nothing."
LEAST_SHARE = 0.05  # of a step, so that the word of the bars is the word of the step


def art(civ: str) -> str:
    """Give the name of the picture of a civilization."""
    return civ.lower()


def _much(points: int) -> Much:
    size = abs(points)
    if size >= A_LOT:
        return "a lot"
    if size >= PLAINLY:
        return "plainly"
    return "a little" if size else ""


@final
class Cards:
    """Says what a rolled battle holds. The text of a modifier is made from its effects, as that of a piece is."""

    def __init__(self, pool: Pool, prices: Prices, *, measured: bool) -> None:
        """`measured`: whether a loss tells how far the enemies were broken, so that it can pay."""
        self._loss = "A loss pays a little Glory, if you really fought." if measured else UNMEASURED
        self._effects = {each.id: each.effects for each in pool.modifiers}
        self._prices = prices
        self._words = civ_words.Words(load())

    def _text(self, chosen: Chosen) -> str:
        effects = self._effects.get(chosen.id, ())
        if not effects:
            return UNSAID
        piece = Piece("", chosen.id, "bonus", {"normal": effects})
        try:
            text = self._words.card(piece, "normal")
        except (BadDataError, KeyError):  # an effect that has no sentence yet
            return UNSAID
        return f"{text}. Level {chosen.level}: {chosen.level} times over." if chosen.level > 1 else text

    def _modifiers(self, chosen: tuple[Chosen, ...], *, lowers: bool) -> tuple[Modifier, ...]:
        return tuple(Modifier(each.name, self._text(each), _much(each.points), lowers) for each in chosen)

    def _global(self, chosen: Chosen) -> Modifier:
        return self._modifiers((chosen,), lowers=chosen.points < 0)[0]

    def _share(self, found: Rolled) -> float:
        """Say how full the bars are: a fifth for each step that was passed, and the way through this one."""
        value, starts = worth(found, self._prices), self._prices.steps
        step = sum(value >= start for start in starts)
        low = starts[step - 1] if step else 0
        high = starts[step] if step < len(starts) else 2 * low
        through = (value - low) / (high - low)
        return (step + max(LEAST_SHARE, min(1.0, through))) / (len(starts) + 1)

    def _reward(self, found: Rolled) -> Reward:
        said = estimate(found, self._prices)
        crowns: tuple[RewardKind, ...] = ("crown",) if worth(found, self._prices) >= self._prices.crown_every else ()
        return Reward(
            share=self._share(found),
            raised=", ".join(said.raised) or "Nothing",
            lowered=", ".join(said.lowered) or "Nothing",
            about=("A guess, until enough battles are played",),
            kinds=("glory", "shard", *crowns, "item"),
            loss=self._loss,
        )

    def board(self, found: Rolled) -> Board:
        """Give the battle as the table shows it."""
        spec = field_map.spec(found)
        archetype = ARCHETYPES[spec.archetype]
        ally = (Seat(found.ally, art(found.ally), ally=True, curses=()),) if found.ally else ()
        enemies = tuple(
            Seat(each.civ, art(each.civ), ally=False, curses=self._modifiers(each.curses, lowers=False))
            for each in found.enemies
        )
        return Board(
            number=found.number,
            map=archetype.name,
            map_art=spec.archetype,
            dials=dial_words(archetype.dials, spec.dials),
            goal=CONQUER,
            side=_side(found),
            globals=tuple(self._global(each) for each in found.globals),
            boons=self._modifiers(found.boons, lowers=True),
            seats=(*ally, *enemies),
            reward=self._reward(found),
        )


def _side(found: Rolled) -> str:
    if found.side is Side.ALLY:
        return "You have an ally"
    if len(found.enemies) == 1:
        return "One against one"
    return "Everyone for themselves" if found.side is Side.APART else "The enemies hold together"
