"""An effect that is the game's own commands reaches a player as the data has them."""

import pytest

from crucible.bench.group import Chosen, Refused, choose
from crucible.bench.measures import RESOURCE
from crucible.civs.borrowed_list import WANTED
from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.civs.words import Words
from crucible.give.commands import commands
from crucible.give.model import Change
from crucible.give.script import script

CATALOGUE = load()


def _changes(name: str, from_age: str = "") -> list[Change]:
    found = commands(CATALOGUE, Effect("as_game", stat=name, from_age=from_age))
    return [each for each in found if isinstance(each, Change)]


def test_every_wanted_effect_is_taken_from_the_data_and_used_by_a_piece() -> None:
    used = {e.stat for p in CATALOGUE.pieces.values() for v in p.versions.values() for e in v if e.do == "as_game"}

    assert set(WANTED) == set(CATALOGUE.borrowed) == used


def test_a_player_number_is_set_as_the_data_sets_it() -> None:
    assert _changes("no_decay") == [Change(0, "cModResource", 292, "cAttributeSet", 1.0)]


def test_a_command_waits_for_the_later_of_its_age_and_the_age_of_the_piece() -> None:
    assert sorted({each.age for each in _changes("nomads")}) == [2, 3]
    assert {each.age for each in _changes("no_decay", "imperial")} == {3}


def test_a_hidden_technology_is_researched() -> None:
    text = script({1: _changes("no_building_requirements")}, {1: (0, 0)})

    assert "xsResearchTechnology(638, true, false, 1);" in text


def test_the_card_says_what_the_entry_says_with_the_number_first() -> None:
    card = Words(CATALOGUE).card(CATALOGUE.piece("tupi/fallen_refund"), "normal")

    assert card.startswith("15% of the cost back: units that you lose")


def test_the_bench_reads_what_a_borrowed_command_changes() -> None:
    found = choose(CATALOGUE, "jurchens/no_decay", "normal")

    assert isinstance(found, Chosen)
    assert {each.key.kind for each in found.measures} == {RESOURCE}


@pytest.mark.parametrize("key", ["saracens/bimaristan", "khmer/no_building_requirements", "khitans/pastures"])
def test_the_bench_claims_nothing_about_what_it_cannot_read(key: str) -> None:
    assert isinstance(choose(CATALOGUE, key, "normal"), Refused)
