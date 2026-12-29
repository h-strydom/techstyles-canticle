"""A thousand rounds of winning, losing, buying and swapping, with everything as if a match had shown it."""

import random
from dataclasses import replace

import pytest
from melee_battles import LIVE
from melee_battles import PRICES as MELEE
from mixing_proofs import PRICES, proven

from crucible.melee import progress
from crucible.melee.model import Setup
from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.mixing import civs, gifts, preview, shop
from crucible.mixing.model import Deal
from crucible.mixing.places import standing
from crucible.mixing.shop import Pick
from crucible.mixing.stock import Stock


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def fought(save: Save, rng: random.Random) -> Save:
    save = progress.start(progress.roll_next(save, LIVE, MELEE, Setup(rng.randrange(1 << 30), "hard")))
    assert save.playing is not None
    win = rng.random() < 0.75
    broken = () if win else (0.6,) * len(save.playing.enemies)
    return progress.settle(save, Result(save.mark, win, broken), MELEE)[0]


def placed(save: Save, stock: Stock, key: str, rng: random.Random) -> Save:
    mixing = save.mixing
    mix = mixing.mixes[mixing.current]
    if any(p.piece.key == key for p in standing(stock, PRICES, mixing, mix)):
        return save
    slots = [p.key for p in stock.own(mix.civ) if p.slot == stock.catalogue.piece(key).slot]
    rng.shuffle(slots)
    card = Deal(key, mixing.owned[key])
    fits = next((s for s in slots if not preview.preview(stock, PRICES, mixing, s, card).refused), None)
    return civs.put(save, stock, PRICES, fits, key) if fits else save


def shopped(save: Save, stock: Stock, rng: random.Random) -> Save:
    save = shop.open_offer(save, stock, PRICES)
    while True:
        swap = shop.swaps_left(save, PRICES) > 0
        glory = save.purse.get("glory", 0)
        usable = [
            n for n, c in enumerate(save.mixing.offer) if swap or shop.cost(save, stock, PRICES, c).glory <= glory
        ]
        if not usable:
            return save
        pick = Pick(save.mixing.number, rng.choice(usable), swap)
        card = save.mixing.offer[pick.place]
        after = shop.take(save, stock, PRICES, pick)
        assert after.mixing.owned[card.piece] == card.version  # no card of an offer is a dead one
        save = placed(after, stock, card.piece, rng)


@pytest.mark.parametrize("civ", ["Britons", "Goths"])
def test_a_thousand_rounds_break_nothing(made_up: Stock, civ: str) -> None:
    rng = random.Random(civ)
    save = civs.create(Save(), made_up, PRICES, civ)
    save = replace(save, mixing=replace(save.mixing, seed=11))
    for _ in range(1000):
        save = shopped(fought(save, rng), made_up, rng)
        assert all(amount >= 0 for amount in save.purse.values())
        keys = [p.piece.key for p in standing(made_up, PRICES, save.mixing, save.mixing.mixes[0])]
        assert len(keys) == len(set(keys))

    _ = gifts.gifts(made_up, PRICES, save.mixing, save.mixing.mixes[0])
    # What is left unbought gives this civilization nothing: there is no card, not a card that is stuck.
    assert save.mixing.offer == ()
    assert shop.open_offer(save, made_up, PRICES) == save
