"""What counting twice gives (Twice Blessed): a number that goes up or down goes so twice as far, in all."""

import math
from pathlib import Path

import pytest
from mixing_proofs import proven
from test_your_civs_screen import opened

from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.give.model import Change
from crucible.melee.save import Save
from crucible.melee.yours import yours
from crucible.mixing.double import again, can_double
from crucible.mixing.model import Mix, Mixing

PIECES = load().pieces
# A bonus that grows with the ages is one effect for each step, on the same number.
STAGED = ("goths/cheap_infantry", "byzantines/building_hp", "celts/infantry_speed", "franks/cheap_castles")


def _in_all(effects: tuple[Effect, ...], stat: str) -> float:
    return math.prod(each.value or 0 for each in effects if each.stat == stat)


@pytest.mark.parametrize(("once", "twice"), [(0.8, 0.6), (1.25, 1.5), (0.5, 0.2), (0.3, 0.2)])
def test_a_factor_counts_twice_and_a_discount_ends_at_80_percent(once: float, twice: float) -> None:
    effect = Effect("times", stat="food_cost", value=once)

    assert _in_all((effect, *again((effect,), {})), "food_cost") == pytest.approx(twice)


@pytest.mark.parametrize("key", STAGED)
def test_the_steps_of_a_bonus_count_twice_as_a_whole(key: str) -> None:
    effects = PIECES[key].versions["normal"]
    more = again(effects, load().prices)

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


def _extra(civ: str, base: str, tmp_path: Path) -> dict[int, float]:
    """Give what the script adds to each building's price for a bonus of the civilization that counts twice."""
    stock = proven(tmp_path)
    mixing = Mixing(civ=civ, main=civ, mixes=(Mix(civ, twice=base),))
    found: dict[int, float] = {}
    for each in yours(mixing, stock).commands:
        assert isinstance(each, Change)
        found[each.target] = found.get(each.target, 0) + each.value
    return found


@pytest.mark.parametrize(
    ("civ", "base", "building", "extra"),
    [
        ("Bohemians", "bohemians/cheap_blacksmith", "Blacksmith", -20),  # 150 wood: -100 and then -120 in all
        ("Bohemians", "bohemians/cheap_blacksmith", "University", -60),  # 200 wood: -160 in all
        ("Cumans", "cumans/cheap_ranges", "Archery Range", -65),  # 175 wood: -75 and then -140 in all
        ("Cumans", "cumans/cheap_ranges", "Stable", -65),
    ],
)
def test_a_fixed_discount_that_counts_twice_stops_at_80_percent_of_the_price(
    tmp_path: Path, civ: str, base: str, building: str, extra: int
) -> None:
    number = load().things[building][0]

    assert _extra(civ, base, tmp_path)[number] == extra


def test_every_fixed_discount_of_a_bonus_has_the_prices_to_stop_at() -> None:
    catalogue = load()
    named = {
        (each.stat.removesuffix("_cost"), name)
        for piece in catalogue.pieces.values()
        for effects in piece.versions.values()
        if piece.slot == "bonus" and can_double(effects)
        for each in effects
        if each.do == "add" and each.stat.endswith("_cost") and (each.value or 0) < 0
        for name in each.on
    }

    assert named
    assert not {(resource, name) for resource, name in named if name not in catalogue.prices.get(resource, {})}


def test_your_civs_shows_the_discount_that_is_given(tmp_path: Path) -> None:
    mixing = Mixing(civ="Bohemians", main="Bohemians", mixes=(Mix("Bohemians", twice="bohemians/cheap_blacksmith"),))
    save = Save(mixing=mixing, upgrades={"twice_blessed": 1})

    shown = opened(tmp_path, proven(tmp_path), save).your_civs()

    text = next(each.text for each in shown.places if each.key == "bohemians/cheap_blacksmith")
    assert "-120" in text
    assert "-160" in text
    assert "-100" not in text
