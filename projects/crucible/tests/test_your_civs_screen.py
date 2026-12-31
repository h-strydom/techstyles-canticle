"""Your Civs as the screen asks for it: what it is told for each place and piece, and what reaches the save."""

from itertools import count
from pathlib import Path

import pytest
from melee_battles import PRICES
from mixing_proofs import proven
from test_screen import FRANKS

from crucible.civs.load import load
from crucible.melee import save_file
from crucible.melee.save import Save
from crucible.mixing import facts
from crucible.mixing.model import Mix, Mixing, Swap
from crucible.mixing.stock import Stock, unproven
from crucible.screen.civs import Civs
from crucible.screen.melee import Melee
from crucible.session import Session

UNIT, SHEPHERDS = "britons/longbowman", "britons/shepherds"


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def opened(folder: Path, stock: Stock | None, save: Save | None = None) -> Civs:
    if save:
        save_file.write(save, folder / "save.json")
    seeds = count(1)
    return Civs(Melee(Session(None), FRANKS, PRICES, folder / "save.json", stock=stock, draw=lambda: next(seeds)))


def test_every_piece_has_its_facts() -> None:
    assert set(load().pieces) == set(facts.load().pieces)


def test_every_civilization_can_be_chosen_and_shows_its_places(tmp_path: Path) -> None:
    every = tuple({piece.civ for piece in load().pieces.values()})
    civs = opened(tmp_path, None, Save(mixing=Mixing(unlocked=every)))

    for each in civs.your_civs().civs:
        shown = civs.choose(each.name)

        assert shown.civ == each.name
        assert [p.kind for p in shown.places].count("uu") == 1
        assert all(p.text and (p.name or p.kind in ("bonus", "team")) for p in shown.places)
        assert [p.key for p in shown.places if not p.shut] == [p.key for p in shown.places if p.kind == "uu"]


def test_without_a_proof_every_piece_of_another_civilization_says_why(tmp_path: Path) -> None:
    civs = opened(tmp_path, None)
    place = next(p for p in civs.your_civs().places if p.kind == "uu")

    found = civs.options(place.key).options

    assert [o.own for o in found if o.current] == [True]
    assert all(o.lock for o in found if not o.own)
    with pytest.raises(ValueError, match=found[1].lock[:12]):
        _ = civs.swap(place.key, found[1].key)


def test_an_improvement_is_paid_and_kept(tmp_path: Path, made_up: Stock) -> None:
    start = Save(purse={"shards:Britons": 100}, mixing=Mixing(beaten={SHEPHERDS: "improved"}))
    civs = opened(tmp_path, made_up, start)
    before = next(p for p in civs.your_civs().places if p.key == SHEPHERDS)
    assert before.next

    after = civs.improve(SHEPHERDS)

    place = next(p for p in after.places if p.key == SHEPHERDS)
    assert (place.level, after.shards) == (before.next.level, 100 - before.next.shards)
    assert after.changes
    saved = save_file.read(tmp_path / "save.json").save
    assert saved
    assert saved.mixing.raised == {SHEPHERDS: "improved"}


def test_a_place_that_does_not_exist_is_refused(tmp_path: Path) -> None:
    civs = opened(tmp_path, None)

    with pytest.raises(ValueError, match="place"):
        _ = civs.options(UNIT + "x")
    with pytest.raises(ValueError, match="age"):
        _ = civs.set_age(UNIT, "imperial")


def test_a_technology_that_goes_with_the_unit_says_so(tmp_path: Path) -> None:
    mine = Mixing("Goths", unlocked=("Goths", "Franks"))
    swapped = Mixing(
        "Goths", (Mix("Goths", swaps=(Swap("goths/huskarl", "franks/throwing_axeman"),)),), unlocked=mine.unlocked
    )
    said: list[str] = []
    for folder, mixing in ((tmp_path / "own", mine), (tmp_path / "swapped", swapped)):
        folder.mkdir()
        civs = opened(folder, unproven(load()), Save(mixing=mixing))
        said.append(next(p.text for p in civs.your_civs().places if p.key == "goths/anarchy"))

    own, gone = said
    assert gone != own
