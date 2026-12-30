"""What the player does with his civilizations, and what stops him."""

from dataclasses import replace
from pathlib import Path

import pytest
from mixing_proofs import REAL, proven

from crucible.civs.model import AGES
from crucible.give.model import Change
from crucible.melee import save_file
from crucible.melee.save import Save
from crucible.mixing import change, facts, gifts, stock
from crucible.mixing import have as has
from crucible.mixing.have import Have
from crucible.mixing.model import Mixing
from crucible.mixing.stock import Stock

SHEPHERDS = "britons/shepherds"  # Work rate of shepherds times 1.25.
ARCHERS = "britons/archer_range"
EVERY = frozenset(piece.civ for piece in REAL.pieces.values())
SLOTS = frozenset({"unit", "bonus", "technology"})
NEW = Have(EVERY, places=SLOTS)  # one swap and borrowed pieces at Normal, with every place open
ALL = Have(EVERY, places=SLOTS, swaps=3, finest="perfect", any_age=True)
FACTS = facts.load()


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def open_to(made_up: Stock, save: Save, base: str, mine: Have = NEW) -> str:
    """Give some piece of another civilization that can go into this place now."""
    slot = made_up.catalogue.piece(base).slot
    for key, version in sorted(made_up.offered):
        piece = made_up.catalogue.piece(key)
        fits = version == "normal" and piece.civ != save.mixing.civ and piece.slot == slot
        if fits and not change.lock(made_up, mine, save.mixing, base, key):
            return key
    raise AssertionError("nothing fits")


def given(made_up: Stock, save: Save, finest: str = "normal") -> list[Change]:
    mixing = save.mixing
    found = gifts.gifts(made_up, mixing, mixing.of(mixing.civ), finest)
    return [each for each in found if isinstance(each, Change)]


def test_without_a_proof_nothing_can_be_locked_in(tmp_path: Path) -> None:
    real = stock.stock(REAL, tmp_path)

    said = change.lock(real, NEW, Mixing(), SHEPHERDS, "franks/foragers")

    assert said
    with pytest.raises(ValueError, match=said):
        _ = change.swap(Save(), real, NEW, SHEPHERDS, "franks/foragers")


def test_a_civilization_that_is_not_yours_cannot_give_or_be_chosen(made_up: Stock) -> None:
    mine = Have(frozenset({"Britons"}), places=SLOTS)

    assert "Franks" in change.lock(made_up, mine, Mixing(), SHEPHERDS, "franks/foragers")
    with pytest.raises(ValueError, match="Franks"):
        _ = change.choose(Save(), mine, "Franks")


def test_a_swap_takes_the_own_piece_away_and_can_be_put_back(made_up: Stock) -> None:
    new = open_to(made_up, Save(), SHEPHERDS)
    swapped = change.swap(Save(), made_up, NEW, SHEPHERDS, new)

    assert any(each.value == pytest.approx(1 / 1.25) for each in given(made_up, swapped))
    back = change.swap(swapped, made_up, NEW, SHEPHERDS, SHEPHERDS)
    assert given(made_up, back) == []
    assert back.mixing.mixes == ()


def test_the_swaps_run_out_and_a_piece_stands_only_once(made_up: Stock) -> None:
    new = open_to(made_up, Save(), SHEPHERDS)
    save = change.swap(Save(), made_up, NEW, SHEPHERDS, new)
    other = "franks/mounted_hp"

    assert change.lock(made_up, NEW, save.mixing, ARCHERS, other) == "No swaps left"
    assert change.lock(made_up, ALL, save.mixing, ARCHERS, new) == "In use"
    # Another piece for a place that has a swap takes no further one.
    assert not change.lock(made_up, NEW, save.mixing, SHEPHERDS, open_to(made_up, save, SHEPHERDS))


def test_each_civilization_keeps_its_own_version(made_up: Stock, tmp_path: Path) -> None:
    new = open_to(made_up, Save(), SHEPHERDS)
    save = change.swap(Save(), made_up, NEW, SHEPHERDS, new)
    save = change.choose(save, NEW, "Goths")
    assert given(made_up, save) == []
    save_file.write(save, tmp_path / "save.json")

    loaded = save_file.read(tmp_path / "save.json").save

    assert loaded == save
    assert loaded
    assert given(made_up, change.choose(loaded, NEW, "Britons"))


def test_a_save_of_the_version_before_is_kept_aside(tmp_path: Path) -> None:
    path = tmp_path / "save.json"
    _ = path.write_text('{"version": 1, "won": 3}', encoding="utf-8")

    found = save_file.read(path)

    assert (found.save, found.said != "") == (Save(), True)
    assert list(tmp_path.glob("save.json.old-*"))


def test_the_team_bonus_stays(made_up: Stock) -> None:
    with pytest.raises(ValueError, match="fit"):
        _ = change.swap(Save(), made_up, ALL, "britons/range_work", "franks/knight_sight")


def test_a_technology_keeps_to_its_age_without_out_of_time(made_up: Stock) -> None:
    castle, imperial = "britons/yeomen", "franks/chivalry"

    assert "Out of Time" in change.lock(made_up, NEW, Mixing(), castle, imperial)
    with pytest.raises(ValueError, match="Out of Time"):
        _ = change.set_age(Save(), made_up, NEW, castle, "imperial")


def test_with_out_of_time_a_technology_comes_in_the_chosen_age(made_up: Stock) -> None:
    moved = change.set_age(Save(), made_up, ALL, "britons/yeomen", "imperial")

    ages = {each.age for each in given(made_up, moved) if each.value > 0}

    assert AGES.index("imperial") in ages


def rich(shards: int = 1000) -> Save:
    return Save(purse={"shards:Britons": 10, "shards:Franks": shards}, mixing=Mixing(beaten={SHEPHERDS: "improved"}))


def test_improving_takes_a_beaten_enemy_and_shards_of_your_own_first(made_up: Stock) -> None:
    unbeaten = replace(rich(), mixing=Mixing())
    assert change.improve_lock(unbeaten, made_up, NEW, FACTS, SHEPHERDS)
    assert change.improve_lock(rich(shards=0), made_up, NEW, FACTS, SHEPHERDS)

    after = change.improve(rich(), made_up, NEW, FACTS, SHEPHERDS)

    price = FACTS.shards(SHEPHERDS, "improved")
    assert after.purse == {"shards:Britons": 0, "shards:Franks": 1000 - (price - 10)}
    assert given(made_up, after)
    with pytest.raises(ValueError, match="Perfect"):
        _ = change.improve(after, made_up, NEW, FACTS, SHEPHERDS)


def test_a_borrowed_piece_comes_at_normal_without_finer_pieces(made_up: Stock) -> None:
    save = change.improve(rich(), made_up, NEW, FACTS, SHEPHERDS)
    save = change.choose(save, ALL, "Franks")
    save = change.swap(save, made_up, ALL, "franks/foragers", SHEPHERDS)

    plain = given(made_up, save, "normal")

    assert plain != given(made_up, save, "perfect")
    assert "Finer Pieces" in change.improve_lock(save, made_up, NEW, FACTS, "franks/foragers")


def test_a_new_player_has_one_swap_of_the_unique_unit_only(made_up: Stock) -> None:
    found = has.have(Mixing(), EVERY)

    assert (found.swaps, found.finest, found.any_age, found.lost_arts) == (1, "normal", False, False)
    assert change.lock(made_up, found, Mixing(), SHEPHERDS, "franks/foragers") == change.NOT_OPEN
    with pytest.raises(ValueError, match=change.NOT_OPEN):
        _ = change.swap(Save(), made_up, found, SHEPHERDS, "franks/foragers")
    assert change.lock(made_up, found, Mixing(), "britons/longbowman", "franks/throwing_axeman") != change.NOT_OPEN


def test_one_civilization_is_yours_and_the_save_holds_the_others() -> None:
    assert has.have(Mixing(), EVERY).civs == {"Britons"}
    assert has.have(Mixing(unlocked=("Franks",)), EVERY).civs == {"Britons", "Franks"}
    assert has.have(Mixing(), EVERY, all_civs=True).civs == EVERY


def test_the_unique_unit_is_swapped_and_put_back(made_up: Stock) -> None:
    # The made-up stock has no unit: a castle match proves those. So this one claims it to try the rule.
    shown = replace(
        made_up,
        offered=made_up.offered | {("franks/throwing_axeman", "normal")},
        removable=made_up.removable | {"britons/longbowman"},
    )
    mine = has.have(Mixing(unlocked=("Franks",)), EVERY)

    after = change.swap(Save(), shown, mine, "britons/longbowman", "franks/throwing_axeman")

    assert [each.piece for each in after.mixing.of("Britons").swaps] == ["franks/throwing_axeman"]
    assert change.swap(after, shown, mine, "britons/longbowman", "britons/longbowman").mixing.mixes == ()
