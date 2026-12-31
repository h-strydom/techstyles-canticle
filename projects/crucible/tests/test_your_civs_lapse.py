"""A proof can go away with a new version of the game, and come back. Nothing may break on the way."""

from dataclasses import replace

import pytest
from mixing_proofs import proven

from crucible.complexity.levels import Levels
from crucible.give.commands import commands
from crucible.give.model import Change
from crucible.give.take import effects_of
from crucible.melee.save import Save
from crucible.mixing import change
from crucible.mixing.have import Have
from crucible.mixing.model import Mix, Mixing, Swap
from crucible.mixing.places import standing
from crucible.mixing.stock import Stock

SHEPHERDS, ARCHERS = "britons/shepherds", "britons/archer_range"
HAVE = Have(frozenset({"Britons", "Franks"}), Levels(civ_bonuses=2))


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def without(stock: Stock, key: str) -> Stock:
    return replace(stock, removable=stock.removable - {key})


def stands(stock: Stock, mixing: Mixing) -> list[str]:
    return [p.piece.key for p in standing(stock, mixing, mixing.of("Britons"))]


def test_a_proof_that_returns_does_not_bring_a_piece_twice(made_up: Stock) -> None:
    new = "franks/foragers"
    lapsed = without(made_up, SHEPHERDS)
    save = change.swap(Save(), made_up, HAVE, SHEPHERDS, new)

    meanwhile = change.swap(save, lapsed, HAVE, ARCHERS, new)

    assert stands(made_up, meanwhile.mixing).count(new) == 1


@pytest.mark.parametrize("wrong", ["britons/cheap_town_centers", "franks/chivalry"])
def test_a_saved_piece_of_the_wrong_slot_or_civilization_does_not_stand(made_up: Stock, wrong: str) -> None:
    mixing = Mixing(mixes=(Mix("Britons", (Swap(SHEPHERDS, wrong),)),))

    assert stands(made_up, mixing) == stands(made_up, Mixing())


def test_what_the_bench_refuses_has_no_made_up_proof(made_up: Stock) -> None:
    refused = {"armenians/church_relic", "celts/safe_livestock"}

    assert not {key for key, _ in made_up.offered} & refused


@pytest.mark.parametrize("key", ["berbers/kasbah", "mapuche/butalmapu"])
def test_what_is_for_the_whole_team_is_given_as_shared(made_up: Stock, key: str) -> None:
    effects = effects_of(made_up.catalogue.piece(key), "normal")

    found = [command for each in effects for command in commands(made_up.catalogue, each)]

    assert found
    assert all(isinstance(command, Change) and command.shared for command in found)
