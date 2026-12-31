"""Your Civs is told what the room is, how much is used and what each piece and version takes of it."""

from dataclasses import replace
from pathlib import Path

import pytest
from mixing_proofs import proven
from test_your_civs_screen import opened

from crucible.complexity.levels import Levels
from crucible.melee.save import Save
from crucible.mixing.have import Have
from crucible.mixing.model import Mixing
from crucible.mixing.stock import Stock
from crucible.screen.civs import Civs
from crucible.screen.values import YourCivs

SHEPHERDS = "britons/shepherds"


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def bought(monkeypatch: pytest.MonkeyPatch, levels: Levels) -> None:
    """Give the player these levels of the upgrades, which no shop sells yet."""
    original = Civs._have  # pyright: ignore[reportPrivateUsage] the one place where levels come from

    def have(civs: Civs, save: Save) -> Have:
        return replace(original(civs, save), levels=levels)

    monkeypatch.setattr(Civs, "_have", have)


def place(shown: YourCivs, key: str):
    return next(each for each in shown.places if each.key == key)


def test_your_own_pieces_take_nothing(tmp_path: Path, made_up: Stock) -> None:
    shown = opened(tmp_path, made_up).your_civs()

    assert shown.used == 0
    assert shown.room == made_up.prices.rooms["Britons"]
    assert all(each.cost == 0 for each in shown.places)


def test_a_borrowed_piece_takes_its_cost_and_each_one_offered_says_its_own(
    tmp_path: Path, made_up: Stock, monkeypatch: pytest.MonkeyPatch
) -> None:
    bought(monkeypatch, Levels(civ_bonuses=3))
    civs = opened(tmp_path, made_up, Save(mixing=Mixing(unlocked=("Franks",))))
    _ = civs.your_civs()

    offered = {each.key: each for each in civs.options(SHEPHERDS).options}
    after = civs.swap(SHEPHERDS, "franks/foragers")

    assert offered[SHEPHERDS].cost == 0
    assert offered["franks/foragers"].cost == made_up.prices.costs["franks/foragers"]
    assert place(after, SHEPHERDS).cost == offered["franks/foragers"].cost
    assert after.used == offered["franks/foragers"].cost


def test_each_version_that_is_yours_says_what_the_place_would_take(
    tmp_path: Path, made_up: Stock, monkeypatch: pytest.MonkeyPatch
) -> None:
    bought(monkeypatch, Levels(civ_bonuses=3))
    raised = Mixing(unlocked=("Franks",), raised={"franks/foragers": "improved"})
    civs = opened(tmp_path, made_up, Save(mixing=raised))
    _ = civs.your_civs()
    _ = civs.swap(SHEPHERDS, "franks/foragers")

    shown = civs.set_version(SHEPHERDS, "improved")

    found = {each.level: each.cost for each in place(shown, SHEPHERDS).owned}
    once = made_up.prices.costs["franks/foragers"]
    assert found == {"normal": once, "improved": once + made_up.prices.extras["franks/foragers"]["improved"]}
    assert place(shown, SHEPHERDS).cost == found["improved"] == shown.used
