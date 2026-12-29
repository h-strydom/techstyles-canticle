"""Paying for pieces: once, with a swap or with Glory and shards, and never rolled anew by a restart."""

from dataclasses import replace
from pathlib import Path

import pytest
from mixing_proofs import PRICES, proven

from crucible.melee import save_file
from crucible.melee.save import Save
from crucible.mixing import civs, shop
from crucible.mixing.shop import Pick
from crucible.mixing.stock import Stock


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def started(stock: Stock, **held: int) -> Save:
    purse = {"glory": held.get("glory", 0)}
    return civs.create(Save(won=held.get("won", 0), purse=purse), stock, PRICES, "Britons")


def test_an_offer_holds_new_pieces_of_others_and_one_improvement(made_up: Stock) -> None:
    offer = started(made_up).mixing.offer

    assert len(offer) == PRICES.cards
    assert len({card.piece for card in offer}) == len(offer)
    others = [card for card in offer if not card.piece.startswith("britons/")]
    assert all(card.version == "normal" for card in others)
    assert len(offer) - len(others) == PRICES.improvements
    assert all(made_up.catalogue.piece(card.piece).slot != "team" for card in offer)


def test_a_card_is_paid_for_once(made_up: Stock) -> None:
    save = started(made_up, won=2)
    pick = Pick(save.mixing.number, 0, with_swap=True)

    once = shop.take(save, made_up, PRICES, pick)
    twice = shop.take(once, made_up, PRICES, pick)

    assert once.mixing.owned[save.mixing.offer[0].piece] == save.mixing.offer[0].version
    assert shop.swaps_left(once, PRICES) == 1
    assert twice == once
    assert once.mixing.number > save.mixing.number


def test_without_a_swap_shards_and_glory_pay(made_up: Stock) -> None:
    save = started(made_up, glory=1000)
    card = save.mixing.offer[0]
    shards = f"shards:{made_up.catalogue.piece(card.piece).civ}"
    save = replace(save, purse={**save.purse, shards: 2})

    taken = shop.take(save, made_up, PRICES, Pick(save.mixing.number, 0, with_swap=False))

    assert taken.purse[shards] == 0
    assert 0 < save.purse["glory"] - taken.purse["glory"] < PRICES.glory[card.version]


@pytest.mark.parametrize("with_swap", [True, False])
def test_nothing_is_taken_without_the_means(made_up: Stock, *, with_swap: bool) -> None:
    save = started(made_up)

    with pytest.raises(ValueError, match=r"swap|Glory"):
        _ = shop.take(save, made_up, PRICES, Pick(save.mixing.number, 0, with_swap=with_swap))


def test_a_restart_or_a_new_mix_deals_no_other_cards(made_up: Stock, tmp_path: Path) -> None:
    save = started(made_up)
    save_file.write(save, tmp_path / "save.json")

    loaded = save_file.read(tmp_path / "save.json").save

    assert loaded is not None
    assert shop.open_offer(loaded, made_up, PRICES).mixing.offer == save.mixing.offer
    anew = civs.create(civs.forget(loaded, 0), made_up, PRICES, "Britons")
    assert anew.mixing.offer == save.mixing.offer


def test_rolling_again_costs_glory_once(made_up: Stock) -> None:
    save = started(made_up, glory=PRICES.reroll)

    rolled = shop.reroll(save, made_up, PRICES, save.mixing.number)

    assert rolled.mixing.offer != save.mixing.offer
    assert rolled.purse["glory"] == 0
    assert shop.reroll(rolled, made_up, PRICES, save.mixing.number) == rolled
