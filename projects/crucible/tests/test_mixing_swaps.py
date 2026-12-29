"""Putting pieces into a civilization, and what a battle then gives."""

from dataclasses import replace
from pathlib import Path

import pytest
from mixing_proofs import PRICES, REAL, proven

from crucible.civs.model import AGES
from crucible.give.commands import Change
from crucible.melee import save_file
from crucible.melee.save import Save
from crucible.mixing import civs, gifts, preview, stock
from crucible.mixing.model import Deal, Mixing
from crucible.mixing.places import standing
from crucible.mixing.stock import Stock

SHEPHERDS = "britons/shepherds"  # Work rate of shepherds times 1.25.
ARCHERS = "britons/archer_range"


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def owning(stock_: Stock, civ: str, *keys: str) -> Save:
    save = civs.create(Save(), stock_, PRICES, civ)
    return replace(save, mixing=replace(save.mixing, owned=dict.fromkeys(keys, "normal")))


def fitting(stock_: Stock, save: Save, base: str) -> str:
    """Give some piece of another civilization that can go into this slot."""
    civ = save.mixing.mixes[save.mixing.current].civ
    for key, version in sorted(stock_.offered):
        piece = stock_.catalogue.piece(key)
        if version != "normal" or piece.civ == civ:
            continue
        if not preview.preview(stock_, PRICES, save.mixing, base, Deal(key, version)).refused:
            return key
    raise AssertionError("nothing fits")


def test_without_a_proof_nothing_can_be_mixed(tmp_path: Path) -> None:
    real = stock.stock(REAL, tmp_path)
    save = civs.create(Save(), real, PRICES, "Britons")

    assert save.mixing.offer == ()
    assert all(place.held for place in standing(real, PRICES, save.mixing, save.mixing.mixes[0]))
    assert gifts.gifts(real, PRICES, save.mixing, save.mixing.mixes[0]) == []


def test_a_swap_takes_the_own_piece_away_and_can_be_undone(made_up: Stock) -> None:
    save = owning(made_up, "Britons")
    new = fitting(made_up, save, SHEPHERDS)
    save = owning(made_up, "Britons", new)

    said = preview.preview(made_up, PRICES, save.mixing, SHEPHERDS, Deal(new, "normal"))
    swapped = civs.put(save, made_up, PRICES, SHEPHERDS, new)
    given = gifts.gifts(made_up, PRICES, swapped.mixing, swapped.mixing.mixes[0])

    assert said.lost
    assert said.won
    assert said.lost != said.won
    undone = [c for c in given if isinstance(c, Change) and c.value == pytest.approx(1 / 1.25)]
    assert undone
    assert len(given) > len(undone)
    back = civs.put(swapped, made_up, PRICES, SHEPHERDS, SHEPHERDS)
    assert gifts.gifts(made_up, PRICES, back.mixing, back.mixing.mixes[0]) == []


def test_a_piece_stands_only_once(made_up: Stock) -> None:
    save = owning(made_up, "Britons")
    new = fitting(made_up, save, SHEPHERDS)
    save = civs.put(owning(made_up, "Britons", new), made_up, PRICES, SHEPHERDS, new)

    with pytest.raises(ValueError, match="stands"):
        _ = civs.put(save, made_up, PRICES, ARCHERS, new)


def test_a_piece_without_anything_to_work_on_is_refused(made_up: Stock) -> None:
    # Only the Franks can research Chivalry, and only Mongols and Persians and few others have no part in this one.
    save = owning(made_up, "Britons", "gurjaras/camel_elephant_train")
    card = Deal("gurjaras/camel_elephant_train", "normal")
    slot = next(p.key for p in made_up.own("Britons") if p.slot == "technology")

    assert preview.preview(made_up, PRICES, save.mixing, slot, card).refused


def test_an_unowned_piece_cannot_be_put(made_up: Stock) -> None:
    save = owning(made_up, "Britons")

    with pytest.raises(ValueError, match="not yours"):
        _ = civs.put(save, made_up, PRICES, SHEPHERDS, "franks/foragers")


def test_the_team_bonus_stays(made_up: Stock) -> None:
    save = civs.create(Save(), made_up, PRICES, "Britons")
    places = standing(made_up, PRICES, save.mixing, save.mixing.mixes[0])

    assert [p.held != "" for p in places if p.own.slot == "team"] == [True]


def test_several_mixes_are_kept_and_one_is_in_use(made_up: Stock, tmp_path: Path) -> None:
    save = civs.create(civs.create(Save(), made_up, PRICES, "Britons"), made_up, PRICES, "Franks")
    save = civs.choose(save, 0)
    save_file.write(save, tmp_path / "save.json")

    loaded = save_file.read(tmp_path / "save.json").save

    assert loaded == save
    assert [mix.civ for mix in civs.forget(save, 0).mixing.mixes] == ["Franks"]


def test_a_save_from_before_mixing_keeps_its_progress(tmp_path: Path) -> None:
    path = tmp_path / "save.json"
    save_file.write(Save(won=3), path)
    text = path.read_text(encoding="utf-8")
    _ = path.write_text(text[: text.index(',\n "mixing"')] + "\n}", encoding="utf-8")

    loaded = save_file.read(path).save

    assert loaded == Save(won=3, mixing=Mixing())


def test_a_swapped_technology_waits_for_the_age_on_its_card(made_up: Stock) -> None:
    slot = next(p.key for p in made_up.own("Britons") if p.slot == "technology")
    save = owning(made_up, "Britons")
    new = next(
        key
        for key, version in sorted(made_up.offered)
        if version == "normal"
        and made_up.catalogue.piece(key).slot == "technology"
        and not preview.preview(made_up, PRICES, save.mixing, slot, Deal(key, version)).refused
    )
    swapped = civs.put(owning(made_up, "Britons", new), made_up, PRICES, slot, new)
    removed_only = 1  # the button of the own technology is switched off from the start

    given = gifts.gifts(made_up, PRICES, swapped.mixing, swapped.mixing.mixes[0])

    age = AGES.index(made_up.catalogue.piece(new).age)
    assert {c.age for c in given[removed_only:] if isinstance(c, Change)} == {age}
