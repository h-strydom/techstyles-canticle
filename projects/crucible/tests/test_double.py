"""What counting twice gives (Twice Blessed): a number that goes up or down goes so twice as far, in all."""

import math

import pytest

from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.mixing.double import again, can_double

PIECES = load().pieces
# A bonus that grows with the ages is one effect for each step, on the same number.
STAGED = ("goths/cheap_infantry", "byzantines/building_hp", "celts/infantry_speed", "franks/cheap_castles")


def _in_all(effects: tuple[Effect, ...], stat: str) -> float:
    return math.prod(each.value or 0 for each in effects if each.stat == stat)


@pytest.mark.parametrize(("once", "twice"), [(0.8, 0.6), (1.25, 1.5), (0.5, 0.2), (0.3, 0.2)])
def test_a_factor_counts_twice_and_a_discount_ends_at_80_percent(once: float, twice: float) -> None:
    effect = Effect("times", stat="food_cost", value=once)

    assert _in_all((effect, *again((effect,))), "food_cost") == pytest.approx(twice)


@pytest.mark.parametrize("key", STAGED)
def test_the_steps_of_a_bonus_count_twice_as_a_whole(key: str) -> None:
    effects = PIECES[key].versions["normal"]
    more = again(effects)

    assert len(more) == len(effects)
    for upto in range(1, len(effects) + 1):  # at each age, as the steps before it hold then
        for stat in {each.stat for each in effects[:upto]}:
            once = _in_all(effects[:upto], stat)
            expected = max(2 * once - 1, 0.2)
            assert _in_all((*effects[:upto], *more[:upto]), stat) == pytest.approx(expected, rel=1e-3)


def test_what_is_only_there_or_not_cannot_count_twice() -> None:
    assert not can_double((Effect("train", on=("Camel Scout",)),))
    assert not can_double((Effect("train", on=("Camel Scout",)), Effect("times", stat="food_cost", value=0.8)))
    assert not can_double((Effect("times", stat="food_cost", value=0),))
