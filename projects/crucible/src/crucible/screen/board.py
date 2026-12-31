"""Puts a rolled battle into the words of the screen."""

from typing import final

from crucible.civs.load import BadDataError, load
from crucible.goals import GOALS
from crucible.maps.archetypes import ALL
from crucible.maps.make import Spec
from crucible.melee import field_map
from crucible.melee.model import Chosen, Kind, Rolled, Side
from crucible.melee.pay import draw_weights
from crucible.melee.pool import Pool
from crucible.melee.prices import Prices
from crucible.screen import modifier_words
from crucible.screen.map_signs import signs
from crucible.screen.values import Board, Goal, Modifier, Much, Reward, RewardKind, Seat, Share

A_LOT, PLAINLY = 30, 20  # points from which a modifier moves the reward "a lot", and from which plainly
UNSAID = "What it does is not written yet."
PAYS = "Each fallen enemy pays one of"
WIN = "A win pays two more."
NAMES: dict[str, tuple[RewardKind, str, str]] = {
    "glory": ("glory", "Glory", "Glory"),
    "shards": ("shard", "Shards", "Shards"),
    "item": ("item", "Item", "an item"),
}


# A map with levels has the picture of the map that it is one of.
MAP_ART = {
    "arabia-2": "arabia",
    "black-forest-2": "black-forest",
    "pit-gold": "golden-pit",
    "divide-everything": "divide-passes",
}


def _map_art(spec: Spec) -> str:
    """Give the name of the picture of a map: one with something in its middle has a picture for each such thing."""
    archetype = ALL[spec.archetype]
    if not archetype.feature:
        return MAP_ART.get(spec.archetype, spec.archetype)
    dial = next(each for each in archetype.dials if each.name == archetype.feature)
    name = f"{spec.archetype}-{spec.dials.get(dial.name, dial.usual)}"
    return MAP_ART.get(name, name)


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


# Who a modifier that is not yours falls on, as its text says it.
WHOSE = {Kind.CURSE: "Enemies", Kind.GLOBAL: "Everyone"}


@final
class Cards:
    """Says what a rolled battle holds. The text of a modifier is made from its effects, as that of a piece is."""

    def __init__(self, pool: Pool, prices: Prices) -> None:
        self._effects = {each.id: each.effects for each in pool.modifiers}
        self._whose = {each.id: WHOSE[each.kind] for each in pool.modifiers if each.kind in WHOSE}
        self._prices = prices
        self._catalogue = load()

    def text(self, chosen: Chosen) -> str:
        """Say what a modifier does, at its level, and whom it falls on when that is not you alone."""
        effects = self._effects.get(chosen.id, ())
        if not effects:
            return UNSAID
        try:
            text = modifier_words.said(self._catalogue, effects, chosen.level)
        except (BadDataError, KeyError):  # an effect that has no words yet
            return UNSAID
        whose = self._whose.get(chosen.id)
        return f"{text}: {whose}" if whose and any(each.do != "no_woods" for each in effects) else text

    def _modifiers(self, chosen: tuple[Chosen, ...], *, lowers: bool) -> tuple[Modifier, ...]:
        return tuple(Modifier(each.name, self.text(each), _much(each.points), lowers) for each in chosen)

    def _global(self, chosen: Chosen) -> Modifier:
        return self._modifiers((chosen,), lowers=chosen.points < 0)[0]

    def _certain(self, dry: int) -> str:
        """Say how near the item is that comes for sure."""
        more = self._prices.item_certain_after - dry
        if more <= 0:
            return "Your next win surely brings one."
        return f"After {more} more {'win' if more == 1 else 'wins'} without one, the next surely brings one."

    def _reward(self, found: Rolled, dry: int, *, items: bool) -> Reward:
        weights = draw_weights(found, self._prices)
        if not items:  # an item that cannot be had is paid as Shards
            weights["shards"] += weights.pop("item")
        tips = {"item": self._certain(dry)}
        shares = tuple(
            Share(NAMES[key][0], NAMES[key][1], weight, tips.get(key, "")) for key, weight in weights.items()
        )
        often = [NAMES[key][2] for key in sorted(weights, key=lambda key: -weights[key])]
        return Reward(PAYS, shares, f"Most often {', then '.join(often)}", WIN)

    def board(self, found: Rolled, dry: int = 0, *, items: bool = True) -> Board:
        """Give the battle as the table shows it. `dry` counts the wins in a row without an item.

        Without `items` there is none left that a win could bring.
        """
        spec = field_map.spec(found)
        archetype = ALL[spec.archetype]
        goal = GOALS[found.goal]
        ally = (Seat(found.ally, art(found.ally), ally=True, curses=()),) if found.ally else ()
        enemies = tuple(
            Seat(each.civ, art(each.civ), ally=False, curses=self._modifiers(each.curses, lowers=False))
            for each in found.enemies
        )
        return Board(
            number=found.number,
            map=archetype.name,
            map_art=_map_art(spec),
            signs=signs(archetype.dials, spec.dials),
            goal=Goal(goal.name, goal.text),
            side=_side(found),
            globals=tuple(self._global(each) for each in found.globals),
            boons=self._modifiers(found.boons, lowers=True),
            seats=(*ally, *enemies),
            reward=self._reward(found, dry, items=items),
        )


def _side(found: Rolled) -> str:
    if found.side is Side.ALLY:
        return "You have an ally"
    if len(found.enemies) == 1:
        return "One against one"
    return "Everyone for themselves" if found.side is Side.APART else "The enemies hold together"
