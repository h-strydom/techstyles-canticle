"""The most that all discounts together take from a price: 80% for you, 90% for a computer (the owner's rule).

The price is followed here as the game does it: what the civilization has by itself, and then the script.
"""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import cast

import pytest
from melee_battles import battle
from mixing_proofs import proven

from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.give.commands import UndeliverableError, commands, numbers_of, technologies_of
from crucible.give.floor import floored, further
from crucible.give.model import Change, Command
from crucible.melee import pool
from crucible.melee.battle_of import battle_of
from crucible.melee.yours import Yours, yours
from crucible.mixing.double import can_double
from crucible.mixing.model import Mix, Mixing
from crucible.mixing.stock import Stock
from crucible.scenario_gifts import gifts_of

CATALOGUE = load()
SOURCE = Path(__file__).parents[1] / "src" / "crucible"
DATA = (
    "melee/data/pool.json",
    "melee/data/items.json",
    "melee/data/glory_store.json",
    "achievements/data/achievements.json",
)
ATTRIBUTES = {"103": "food", "104": "wood", "105": "gold", "106": "stone"}
RESOURCES = ("food", "wood", "gold", "stone")
FREE = {("things", number) for number in CATALOGUE.things["Outpost"]}

type Key = tuple[str, str, int]  # "things" or "technologies", resource, number


def _lowers(effect: Effect) -> bool:
    cost = effect.stat.endswith("_cost") or effect.do in ("techs_cost", "techs_add")
    if not cost or effect.value is None:
        return False
    return effect.value < (1 if effect.do in ("times", "techs_cost") else 0)


def _found(raw: object) -> Iterator[Effect]:
    if isinstance(raw, list):
        for each in cast("list[object]", raw):
            yield from _found(each)
    elif isinstance(raw, dict):
        read = cast("dict[str, object]", raw)
        if "do" in read:
            yield Effect(**{k: tuple(cast("list[str]", v)) if isinstance(v, list) else v for k, v in read.items()})  # pyright: ignore[reportArgumentType] as the data has it
        else:
            yield from _found(list(read.values()))


def _can(effect: Effect) -> bool:
    try:
        return bool(commands(CATALOGUE, effect))
    except UndeliverableError:
        return False


# Every discount that a Boon, an item, the Glory Store or an achievement has, all at once.
ALL = tuple(
    effect
    for name in DATA
    for effect in _found(cast("object", json.loads((SOURCE / name).read_text(encoding="utf-8"))))
    if _lowers(effect) and _can(effect)
)
DOUBLED = sorted(
    key
    for key, piece in CATALOGUE.pieces.items()
    if piece.slot == "bonus"
    and can_double(piece.versions["normal"])
    and any(each.stat.endswith("_cost") or each.do in ("techs_cost", "techs_add") for each in piece.versions["normal"])
)


def _own(civ: str) -> Iterator[tuple[list[Key], float, float]]:
    """Give what the game takes from the prices of a civilization by itself: the keys, a factor and an amount."""
    for piece in CATALOGUE.pieces.values():
        if piece.civ != civ:
            continue
        for each in piece.versions["normal"]:
            stat = each.stat.removesuffix("_cost")
            try:
                if each.do in ("times", "add") and each.stat.endswith("_cost"):
                    keys = [("things", stat, n) for n in numbers_of(CATALOGUE, each)]
                elif each.do in ("techs_cost", "techs_add", "techs_cost_all"):
                    every = each.do == "techs_cost_all"
                    found = (
                        CATALOGUE.bases["technologies"]["food"].keys() | CATALOGUE.bases["technologies"]["gold"].keys()
                    )
                    numbers = found if every else technologies_of(CATALOGUE, each)
                    keys = [("technologies", r, n) for r in each.resources or RESOURCES for n in numbers]
                else:
                    continue
            except UndeliverableError:
                continue
            if each.do in ("add", "techs_add"):
                yield keys, 1.0, each.value or 0
            else:
                yield keys, (each.sets if each.do == "techs_cost_all" else each.value) or 0.0, 0.0


def _keys(change: Change) -> Key | None:
    if change.effect in ("cMulAttribute", "cAddAttribute") and change.what in ATTRIBUTES:
        return ("things", ATTRIBUTES[change.what], change.target)
    if change.effect == "cModifyTech" and change.what.endswith("Cost"):
        return ("technologies", change.what[8:-4].lower(), change.target)
    return None


def _too_cheap(civ: str, found: list[Command], end: float) -> list[str]:
    """Name each price that ends below the given part of what the game asks, and is not made free on purpose."""
    base = CATALOGUE.bases
    price: dict[Key, float] = {
        (kind, resource, n): p for kind, of in base.items() for resource, some in of.items() for n, p in some.items()
    }
    free: set[Key] = set()
    for keys, factor, amount in _own(civ):
        for key in (k for k in keys if k in price):
            price[key] = price[key] * factor + amount
            if not factor:
                free.add(key)
    changes = [c for c in found if isinstance(c, Change)]
    lowers = [c for c in changes if (c.value < 1 if "Mul" in c.effect + c.what else c.value < 0)]
    raises = [c for c in changes if c not in lowers]
    for change in (*raises, *sorted(lowers, key=lambda c: (c.age, c.of))):
        key = _keys(change)
        if key is None or key not in price:
            continue
        times = "Mul" in change.effect + change.what
        price[key] = price[key] * change.value if times else price[key] + change.value
        if times and not change.value:
            free.add(key)
    return [
        f"{key}: {price[key]:.1f} of {base[key[0]][key[1]][key[2]]}"
        for key in price
        if key not in free and (key[0], key[2]) not in FREE and price[key] < base[key[0]][key[1]][key[2]] * end - 0.01
    ]


@pytest.fixture(scope="module")
def stock(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("proofs"))


def _gifts(stock: Stock, key: str) -> dict[int, list[Command]]:
    civ = CATALOGUE.pieces[key].civ
    mine = yours(Mixing(civ=civ, main=civ, mixes=(Mix(civ, twice=key),)), stock)
    worst = Yours(civ, mine.commands, effects=ALL)
    return gifts_of(CATALOGUE, battle_of(battle(), pool.load(), 1, worst))


def test_every_discount_is_among_those_that_are_tried() -> None:
    assert len(ALL) > 20
    assert {
        "cumans/cheap_ranges",
        "britons/cheap_town_centers",
        "bulgarians/smith_food",
        "goths/cheap_infantry",
    } <= set(DOUBLED)


@pytest.mark.parametrize("key", DOUBLED)
def test_all_discounts_together_stop_at_80_percent_of_the_price(stock: Stock, key: str) -> None:
    assert _too_cheap(CATALOGUE.pieces[key].civ, _gifts(stock, key)[1], 0.2) == []


def _cut(civ: str, *effects: Effect) -> set[float]:
    """Give the values that the script keeps of these effects for a player of this civilization.

    A building has a number for each of its forms, and all are cut alike.
    """
    found = [command for effect in effects for command in commands(CATALOGUE, effect)]
    return {round(c.value, 6) for c in floored(CATALOGUE, found, civ, [civ], player=True) if isinstance(c, Change)}


def test_one_discount_within_the_end_is_given_whole() -> None:
    assert _cut("Franks", Effect("times", on=("Stable",), stat="wood_cost", value=0.7)) == {0.7}


def test_what_the_game_gives_by_itself_counts_towards_the_end() -> None:
    # The Cumans' Stable is 175 wood, of which the game takes 75. 35 are left at the end, so 0.35 of 100.
    assert _cut("Cumans", Effect("times", on=("Stable",), stat="wood_cost", value=0.1)) == {0.35}
    assert _cut("Cumans", Effect("add", on=("Stable",), stat="wood_cost", value=-90)) == {-65}


def test_what_is_made_free_stays_free() -> None:
    assert _cut("Franks", Effect("times", on=("Stable",), stat="wood_cost", value=0)) == {0}
    assert _cut("Franks", Effect("times", on=("Outpost",), stat="stone_cost", value=0.01)) == {0.01}


def test_a_ruin_takes_no_more_than_what_is_left_to_the_end() -> None:
    held = commands(CATALOGUE, Effect("times", on=("@villagers",), stat="food_cost", value=0.25))

    # The game takes up to 22% from a Hindustani Villager by itself, so the script's 0.25 leaves nothing but a little.
    assert further(CATALOGUE, 0.5, held, ("Hindustanis", ["Hindustanis"]), player=True) == 1.0
    assert further(CATALOGUE, 0.5, held, ("Franks", ["Franks"]), player=True) == pytest.approx(0.8)
