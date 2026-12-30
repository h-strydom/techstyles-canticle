"""What holds for every price: harder never pays less, help never pays more, and no battle is cheap money."""

from dataclasses import replace
from itertools import pairwise

import pytest
from melee_battles import POOL, PRICES, battle, boon, curse

from crucible.melee.model import Chosen, Enemy, Rolled, Setup, Side
from crucible.melee.pay import Reward, lost, won
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.roll import roll
from crucible.melee.worth import Step, estimate, worth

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


def pays_no_less(harder: Rolled, easier: Rolled) -> bool:
    more, less = amounts(won(harder, PRICES)), amounts(won(easier, PRICES))
    return worth(harder, PRICES) >= worth(easier, PRICES) and all(
        more.get(kind, 0) >= less.get(kind, 0) for kind in ("glory", "shards", "crowns")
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
    """Glory, shards and Crowns are at most in proportion to the worth, so only harder battles pay better."""
    for each in ROLLED:
        value, paid = worth(each, PRICES), amounts(won(each, PRICES))
        assert paid["glory"] <= max(1, value * PRICES.glory)
        assert paid.get("shards", 0) <= value * PRICES.shards
        assert paid.get("crowns", 0) <= value / PRICES.crown_every
    cheapest, dearest = min(ROLLED, key=lambda r: worth(r, PRICES)), max(ROLLED, key=lambda r: worth(r, PRICES))
    assert amounts(won(dearest, PRICES))["glory"] > 10 * amounts(won(cheapest, PRICES))["glory"]


def glory(rewards: list[Reward]) -> int:
    return amounts(rewards).get("glory", 0)


def fallen(count: int) -> tuple[float, ...]:
    return (1.0,) * count


def loss(rolled: Rolled, broken: tuple[float, ...]) -> list[Reward]:
    """Pay a loss in which each enemy that is wholly broken was also defeated."""
    return lost(rolled, PRICES, broken=broken, defeated=tuple(part == 1.0 for part in broken))


def test_a_loss_pays_more_the_further_the_enemies_were_broken_and_less_than_the_win() -> None:
    for each in ROLLED:
        enemies, win = len(each.enemies), glory(won(each, PRICES))
        ladder = [(part / 4,) * enemies for part in range(5)] + [fallen(count) for count in range(enemies)]
        ladder.sort(key=lambda broken: (broken.count(1.0), sum(broken)))
        paid = [glory(loss(each, broken)) for broken in ladder]
        assert all(amount < win for amount in paid)
        by_fallen = [glory(loss(each, fallen(count))) for count in range(enemies)]
        by_part = [glory(lost(each, PRICES, broken=(part / 10,) * enemies)) for part in range(11)]
        assert by_fallen == sorted(by_fallen)
        assert by_part == sorted(by_part)


def test_resigning_and_a_killed_villager_pay_nothing() -> None:
    for enemies in (1, 7):
        assert lost(battle(enemies), PRICES, broken=()) == []
        assert lost(battle(enemies), PRICES, broken=(0.0,) * enemies) == []
        assert lost(battle(enemies), PRICES, broken=(0.01,)) == []


def test_what_is_no_part_of_an_enemy_is_not_paid_for() -> None:
    assert lost(battle(1), PRICES, broken=(float("nan"),)) == []
    assert lost(battle(1), PRICES, broken=(-3.0,)) == []
    assert lost(battle(1), PRICES, broken=(9.0, 9.0)) == lost(battle(1), PRICES, broken=(1.0,))


def test_a_loss_stays_under_half_of_a_plain_duel_while_fewer_than_half_fell() -> None:
    plain = glory(won(battle(1), PRICES))
    for enemies in range(1, 8):
        big = battle(enemies, difficulty="extreme")
        few = (enemies - 1) // 2
        for broken in (fallen(count) + (0.99,) * (enemies - count) for count in range(few + 1)):
            assert glory(loss(big, broken)) < plain / 2
    assert glory(loss(battle(7, difficulty="extreme"), fallen(4))) > plain / 2


def test_a_lost_duel_that_was_fought_pays_a_little() -> None:
    for difficulty in DIFFICULTIES:
        duel = battle(1, difficulty=difficulty)
        win = glory(won(duel, PRICES))
        for part in (0.15, 0.5, 0.99):
            assert 0 < glory(lost(duel, PRICES, broken=(part,))) <= max(1, win / 5)


def test_an_enemy_counts_as_fallen_when_he_is_defeated_and_you_broke_at_least_half_of_him() -> None:
    big = battle(3, difficulty="extreme")
    broken = (0.95, 0.9, 0.0)  # a last building may fall after the last measurement

    def paid(defeated: tuple[bool, ...], parts: tuple[float, ...] = broken) -> int:
        return glory(lost(big, PRICES, broken=parts, defeated=defeated))

    assert paid((True, True, False)) > paid((False, False, False))


def test_an_enemy_whom_others_beat_or_who_resigned_does_not_raise_the_pay() -> None:
    big = battle(3, difficulty="extreme")
    for part in (0.0, 0.3, 0.49):
        broken = (0.95, part, part)
        beaten = lost(big, PRICES, broken=broken, defeated=(False, True, True))
        assert beaten == lost(big, PRICES, broken=broken, defeated=(False, False, False))


def test_a_battle_pays_the_same_each_time() -> None:
    assert all(won(each, PRICES) == won(each, PRICES) for each in ROLLED)


def test_the_estimate_steps_up_with_the_worth_and_says_why() -> None:
    ordered = sorted(ROLLED, key=lambda r: worth(r, PRICES))
    steps = [list(Step).index(estimate(each, PRICES).step) for each in ordered]
    assert steps == sorted(steps)
    assert set(steps) == set(range(len(Step)))
    plain = estimate(battle(1), PRICES)
    helped = estimate(replace(battle(3), ally="Britons", boons=(boon(),)), PRICES)
    assert len(helped.raised) > len(plain.raised)
    assert len(helped.lowered) == 2
    assert not any(str(boon().points) in reason for reason in helped.lowered)
