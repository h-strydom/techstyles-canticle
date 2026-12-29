"""A proof can go away with a new version of the game, and come back. Nothing may break on the way."""

from dataclasses import replace
from itertools import combinations

import pytest
from mixing_proofs import PRICES, proven

from crucible.give.commands import Change, UndeliverableError, commands
from crucible.give.take import effects_of
from crucible.melee.save import Save
from crucible.mixing import civs, preview, shop
from crucible.mixing.model import Deal, Mix, Swap
from crucible.mixing.places import Place, standing
from crucible.mixing.shop import Pick
from crucible.mixing.stock import Stock
from crucible.mixing.together import notes

SHEPHERDS, ARCHERS = "britons/shepherds", "britons/archer_range"


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def without(stock: Stock, key: str) -> Stock:
    return replace(stock, removable=stock.removable - {key})


def britons(stock: Stock, **owned: str) -> Save:
    save = civs.create(Save(won=9), stock, PRICES, "Britons")
    return replace(save, mixing=replace(save.mixing, owned=owned))


def stands(stock: Stock, save: Save) -> list[str]:
    return [p.piece.key for p in standing(stock, PRICES, save.mixing, save.mixing.mixes[save.mixing.current])]


def test_a_proof_that_returns_does_not_bring_a_piece_twice(made_up: Stock) -> None:
    new = "franks/foragers"
    save = britons(made_up, **{new: "normal"})
    save = civs.put(save, made_up, PRICES, SHEPHERDS, new)

    meanwhile = civs.put(save, without(made_up, SHEPHERDS), PRICES, ARCHERS, new)

    assert stands(made_up, meanwhile).count(new) == 1


@pytest.mark.parametrize("wrong", ["britons/cheap_town_centers", "franks/chivalry"])
def test_a_saved_piece_of_the_wrong_slot_or_civilization_does_not_stand(made_up: Stock, wrong: str) -> None:
    save = britons(made_up, **{wrong: "normal"})
    mixing = replace(save.mixing, mixes=(Mix("Britons", (Swap(SHEPHERDS, wrong),)),))

    assert stands(made_up, replace(save, mixing=mixing)) == stands(made_up, britons(made_up))


def test_an_improvement_that_would_give_nothing_takes_no_swap(made_up: Stock) -> None:
    save = britons(made_up)
    save = replace(save, mixing=replace(save.mixing, offer=(Deal(SHEPHERDS, "improved"),)))
    lapsed = without(made_up, SHEPHERDS)

    said = preview.preview(lapsed, PRICES, save.mixing, SHEPHERDS, save.mixing.offer[0])
    taken = shop.take(save, lapsed, PRICES, Pick(save.mixing.number, 0, with_swap=True))

    assert said.refused
    assert taken == save
    assert Deal(SHEPHERDS, "improved") not in shop.open_offer(save, lapsed, PRICES).mixing.offer


def test_rolling_again_without_a_civilization_changes_nothing(made_up: Stock) -> None:
    save = civs.forget(britons(made_up), 0)

    assert shop.reroll(save, made_up, PRICES, save.mixing.number) == save


def test_the_preview_says_that_a_technology_comes_free_and_without_a_button(made_up: Stock) -> None:
    save = britons(made_up)
    slot = next(p.key for p in made_up.own("Britons") if p.slot == "technology")
    card = Deal("franks/chivalry", "normal")

    said = preview.preview(made_up, PRICES, save.mixing, slot, card)

    assert any("free" in note and "button" in note for note in said.notes)


def test_what_the_bench_refuses_has_no_made_up_proof(made_up: Stock) -> None:
    refused = {"berbers/maghrebi_camels", "dravidians/medical_corps"}

    assert not {key for key, _ in made_up.offered} & refused


@pytest.mark.parametrize("key", ["berbers/kasbah", "mapuche/butalmapu"])
def test_what_is_for_the_whole_team_is_not_given_to_one(made_up: Stock, key: str) -> None:
    with pytest.raises(UndeliverableError):
        _ = [commands(made_up.catalogue, each) for each in effects_of(made_up.catalogue.piece(key), "normal")]


def _numbers_changed(stock: Stock, key: str, version: str) -> set[tuple[int, str]]:
    found = [c for e in effects_of(stock.catalogue.piece(key), version) for c in commands(stock.catalogue, e)]
    return {(c.target, c.what) for c in found if isinstance(c, Change) and c.effect == "cModifyTech"}


def test_discounts_that_add_up_are_named_for_every_pair(made_up: Stock) -> None:
    cards = {
        (key, version): found
        for key, version in sorted(made_up.offered)
        if (found := _numbers_changed(made_up, key, version))
    }
    missed: list[str] = []
    for one, other in combinations(cards, 2):
        first, second = (made_up.catalogue.piece(key) for key, _ in (one, other))
        if first.key == second.key or not cards[one] & cards[other]:
            continue
        said = notes(made_up, (Place(first, first, one[1]),), Place(second, second, other[1]))
        if not said:
            missed.append(f"{one} {other}")

    assert missed == []
