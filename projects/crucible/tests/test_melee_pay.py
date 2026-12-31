"""What holds for every price: harder never pays less, help never pays more, and no battle is cheap money."""

from dataclasses import replace
from itertools import pairwise

import pytest
from melee_battles import POOL, battle, boon, curse
from melee_battles import PRICES as LIVE

from crucible.melee.model import Chosen, Enemy, Rolled, Setup, Side
from crucible.melee.pay import Reward, lost, won
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.roll import roll
from crucible.melee.worth import worth

# What a draw is comes apart from the region that some of its Shards count for, which test_store holds.
PRICES = replace(LIVE, region_chance=0.0)
ROLLED = [
    roll(POOL, PRICES, Setup(seed, DIFFICULTIES[seed % len(DIFFICULTIES)], potential=seed % 3, number=seed))
    for seed in range(1, 401)
]


def amounts(rewards: list[Reward]) -> dict[str, int]:
    found: dict[str, int] = {}
    for each in rewards:
        kind = "shards" if each.kind == "region" else each.kind  # Shards of a region are Shards all the same
        found[kind] = found.get(kind, 0) + each.amount
    return found


# The kinds are fixed, and the amounts large enough that rounding does not show.
FIXED = replace(
    PRICES, draw={"glory": 1, "shards": 0, "item": 0}, win_sure={"shards": 1, "item": 0}, glory=800.0, shards=160.0
)
NO_POTENTIAL = replace(FIXED, item_per_potential=0)


def pays_no_less(harder: Rolled, easier: Rolled) -> bool:
    more, less = amounts(won(harder, NO_POTENTIAL)), amounts(won(easier, NO_POTENTIAL))
    return worth(harder, PRICES) >= worth(easier, PRICES) and all(
        more.get(kind, 0) >= less.get(kind, 0) for kind in ("glory", "shards")
    )


def test_one_more_enemy_never_pays_less() -> None:
    for each in ROLLED:
        for added in (Enemy("Extra"), Enemy("Extra", (curse(500),))):
            assert pays_no_less(replace(each, enemies=(*each.enemies, added)), each)


def test_a_curse_never_pays_less_and_more_on_the_whole() -> None:
    for each in ROLLED:
        first, *rest = each.enemies
        harder = replace(each, enemies=(replace(first, curses=(*first.curses, curse())), *rest))
        assert pays_no_less(harder, each)
        assert worth(harder, PRICES) > worth(each, PRICES)


def test_a_harder_difficulty_never_pays_less() -> None:
    for each in ROLLED:
        ladder = [replace(each, difficulty=difficulty) for difficulty in DIFFICULTIES]
        assert all(pays_no_less(higher, lower) for lower, higher in pairwise(ladder))


@pytest.mark.parametrize("helps", ["boon", "ally", "global"])
def test_help_never_raises_the_pay(helps: str) -> None:
    for rolled in ROLLED:
        each = replace(rolled, ally="")
        if helps == "boon":
            helped = replace(each, boons=(*each.boons, boon()))
        elif helps == "ally":
            helped = replace(each, ally="Britons")
        else:
            helped = replace(each, globals=(*each.globals, Chosen("full_stores", "High resources", 1, -20)))
        assert pays_no_less(each, helped)
        assert worth(helped, PRICES) < worth(each, PRICES)


def test_the_points_tell_a_duel_from_one_against_four() -> None:
    duel, crowd = battle(1), battle(4)
    assert worth(crowd, PRICES) > 3 * worth(duel, PRICES)
    assert worth(battle(4, Side.APART), PRICES) < worth(crowd, PRICES)  # enemies who fight each other are easier


def test_rolling_for_a_cheap_battle_earns_no_better_rate() -> None:
    """A draw of Glory or shards is never more than the worth times its rate, so only harder battles pay better."""
    for each in ROLLED:
        value = worth(each, PRICES)
        for reward in won(each, PRICES):
            assert reward.kind != "glory" or reward.amount <= max(1, value * PRICES.glory)
            assert reward.kind != "shards" or reward.amount <= max(1, value * PRICES.shards)
    cheapest, dearest = min(ROLLED, key=lambda r: worth(r, PRICES)), max(ROLLED, key=lambda r: worth(r, PRICES))
    assert amounts(won(dearest, FIXED))["glory"] > 10 * amounts(won(cheapest, FIXED))["glory"]


def fallen(count: int, of: int) -> tuple[bool, ...]:
    return (True,) * count + (False,) * (of - count)


def test_each_fallen_enemy_pays_one_draw_in_a_lost_battle_too() -> None:
    for each in ROLLED:
        enemies = len(each.enemies)
        for count in range(enemies + 1):
            paid = lost(each, PRICES, defeated=fallen(count, enemies))
            assert [reward.by for reward in paid] == list(range(count))


def test_a_win_pays_for_every_enemy_and_two_more() -> None:
    for each in ROLLED:
        paid = won(each, PRICES)
        of_the_fallen = [reward for reward in paid if reward.by is not None]
        assert of_the_fallen == lost(each, PRICES, defeated=fallen(len(each.enemies), len(each.enemies)))
        more = [reward for reward in paid if reward.by is None]
        assert len(more) == 2
        assert any(reward.kind in ("shards", "item") for reward in more)


def test_shards_are_of_a_beaten_enemy_and_crowns_never_come_from_a_battle() -> None:
    for each in ROLLED:
        paid = won(each, PRICES)
        of_the_fallen = [reward for reward in paid if reward.kind == "shards" and reward.by is not None]
        assert [reward.civ for reward in of_the_fallen] == [
            each.enemies[reward.by or 0].civ for reward in of_the_fallen
        ]
        assert all(reward.civ in {e.civ for e in each.enemies} for reward in paid if reward.kind == "shards")
        assert not any(reward.kind == "crowns" for reward in paid)


def test_after_enough_wins_without_an_item_the_next_brings_one() -> None:
    for each in ROLLED:
        assert any(reward.item for reward in won(each, PRICES, dry=PRICES.item_certain_after))
    assert not all(any(reward.item for reward in won(each, PRICES)) for each in ROLLED)


def items(rolled: list[Rolled]) -> int:
    return sum(reward.item is not None for each in rolled for reward in won(each, PRICES))


def test_potential_brings_more_items() -> None:
    assert items([replace(each, potential=20) for each in ROLLED]) > items(
        [replace(each, potential=0) for each in ROLLED]
    )


def test_a_battle_pays_the_same_each_time() -> None:
    assert all(won(each, PRICES) == won(each, PRICES) for each in ROLLED)
