"""A bonus that counts twice (Twice Blessed): what is given once more, so that in all it gives double.

The cap of 80% holds over what that gives. A fixed discount on a price stops at 80% of the price, in whole numbers.
What a bonus gives for nothing by itself stays free, and gets nothing more.
"""

from collections.abc import Mapping, Sequence
from dataclasses import replace

from crucible.civs.model import Effect

type Prices = Mapping[str, Mapping[str, int]]  # by resource, then by thing

# What is a factor: 1.25 is a quarter more, 0.75 a quarter less.
_FACTORS = ("times", "faster", "player_times", "techs_cost", "techs_time")
_SUMS = ("add", "give", "start_units", "techs_add", "techs_add_time")
_LEAST = 0.2  # What a factor may come to in all: a discount ends at 80%, and a factor of 0 would make all free.


def can_double(effects: Sequence[Effect]) -> bool:
    """Say whether a piece has something that a second time gives more of. What is there or not has nothing."""
    return any(each.do in _SUMS or (each.do in _FACTORS and each.value) for each in effects) and all(
        each.do in (*_SUMS, *_FACTORS) for each in effects
    )


def again(effects: Sequence[Effect], prices: Prices) -> tuple[Effect, ...]:
    """Give what comes on top of `effects` that hold, so that with it they give double."""
    return tuple(each for _, extra in _more(effects, prices) for each in extra)


def in_all(effects: Sequence[Effect], prices: Prices) -> tuple[Effect, ...]:
    """Give what `effects` come to when they count twice, as a card says it."""
    return tuple(each for one, extra in _more(effects, prices) for each in _merged(one, extra))


def _merged(one: Effect, extra: tuple[Effect, ...]) -> tuple[Effect, ...]:
    if _fixed_discount(one):  # one for each thing, as each stops at its own price
        on = {each.on[0]: each.value or 0 for each in extra}
        return tuple(replace(one, on=(name,), value=(one.value or 0) + on.get(name, 0)) for name in one.on)
    if not one.value:
        return (one,)
    value = extra[0].value or 0
    return (replace(one, value=one.value + value if one.do in _SUMS else one.value * value),)


def _fixed_discount(effect: Effect) -> bool:
    return effect.do == "add" and effect.stat.endswith("_cost") and (effect.value or 0) < 0


def _more(effects: Sequence[Effect], prices: Prices) -> list[tuple[Effect, tuple[Effect, ...]]]:
    """Give each effect with what comes on top of it.

    A bonus that grows with the ages has one factor for each step on one number. The steps count twice as a whole,
    at each of them: +10% and then +20% in all becomes +20% and then +40%.
    """
    held: dict[Effect, float] = {}  # what one number is times by now, by all that is said of it but the factor
    found: list[tuple[Effect, tuple[Effect, ...]]] = []
    for effect in effects:
        if _fixed_discount(effect):
            found.append((effect, tuple(_discounts(effect, prices, held))))
            continue
        if effect.do in _SUMS or not effect.value:
            found.append((effect, (effect,)))
            continue
        number = replace(effect, value=None, from_age="")
        before = held.get(number, 1.0)
        held[number] = now = before * effect.value
        found.append((effect, (replace(effect, value=_twice(now) / now / (_twice(before) / before)),)))
    return found


def _twice(factor: float) -> float:
    return max(2 * factor - 1, _LEAST)


def _capped(taken: float, price: int) -> float:
    """Give what a fixed discount of `taken` comes to when it counts twice."""
    return max(taken, min(2 * taken, price * 4 // 5))


def _discounts(effect: Effect, prices: Prices, held: dict[Effect, float]) -> list[Effect]:
    """Give what comes on top of a fixed discount, for each thing by itself, as each has a price of its own.

    A thing whose price is not known gets nothing more, as nothing would stop it there.
    """
    found: list[Effect] = []
    for name in effect.on:
        price = prices.get(effect.stat.removesuffix("_cost"), {}).get(name)
        if not price:
            continue
        number = replace(effect, value=None, from_age="", on=(name,))
        before = held.get(number, 0.0)
        held[number] = now = before - (effect.value or 0)
        more = (_capped(now, price) - now) - (_capped(before, price) - before)
        if more:
            found.append(replace(effect, on=(name,), value=-more))
    return found
