"""A roll follows from its seed, and offers only what fits."""

import pytest
from melee_battles import POOL, PRICES

from crucible.melee.model import Kind, Setup, Side
from crucible.melee.pool import Modifier, Opponent, Pool
from crucible.melee.roll import NothingToOfferError, roll

KINDS = {each.id: each for each in POOL.modifiers}


def rolls(potential: int = 0, count: int = 500):
    return [roll(POOL, PRICES, Setup(seed, "moderate", potential)) for seed in range(count)]


def test_the_same_seed_gives_the_same_battle() -> None:
    assert rolls() == rolls()
    assert len({(r.side, r.enemies, r.globals, r.boons) for r in rolls()}) > 400


def test_from_a_duel_to_eight_players() -> None:
    found = rolls(count=2000)
    assert {1 + len(r.enemies) + bool(r.ally) for r in found} == set(range(2, 9))
    for each in found:
        civs = [e.civ for e in each.enemies] + ([each.ally] if each.ally else [])
        assert len(civs) == len(set(civs))
        assert bool(each.ally) == (each.side is Side.ALLY)
        assert each.side is not Side.APART or len(each.enemies) > 1


def test_each_kind_of_modifier_stands_in_its_place() -> None:
    for each in rolls(potential=3):
        assert all(KINDS[g.id].kind is Kind.GLOBAL for g in each.globals)
        assert all(KINDS[b.id].kind is Kind.BOON for b in each.boons)
        for enemy in each.enemies:
            assert all(KINDS[c.id].kind is Kind.CURSE for c in enemy.curses)
            assert len({c.id for c in enemy.curses}) == len(enemy.curses)
            assert all(not KINDS[c.id].levels or c.level <= KINDS[c.id].levels for c in enemy.curses)


def test_enemies_grow_with_potential_without_a_limit() -> None:
    def points(potential: int) -> int:
        return sum(c.points for r in rolls(potential, 100) for e in r.enemies for c in e.curses)

    assert points(0) < points(1) < points(4) < points(20) < points(200)


def test_an_enemy_gets_only_what_it_was_seen_playing() -> None:
    curse = Modifier("a", "A", Kind.CURSE, 10, levels=0)
    other = Modifier("b", "B", Kind.CURSE, 10, levels=0)
    everyone = Modifier("c", "C", Kind.GLOBAL, 10)
    pool = Pool(
        (Opponent("Franks", seen={"a": None, "c": None}), Opponent("Goths", seen={"b": None})),
        (curse, other, everyone),
    )
    for seed in range(200):
        found = roll(pool, PRICES, Setup(seed, "hard", potential=3))
        for enemy in found.enemies:
            assert {c.id for c in enemy.curses} <= set(pool.opponents[enemy.civ == "Goths"].seen)
        if any(e.civ == "Goths" for e in found.enemies):
            assert not found.globals  # the Goths were not seen with it


def test_an_empty_pool_offers_nothing() -> None:
    with pytest.raises(NothingToOfferError):
        _ = roll(Pool(), PRICES, Setup(1, "hard"))
