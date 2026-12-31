"""Achievements: a condition on the battles that are kept."""

from dataclasses import replace

import pytest
from feat_battles import fought, save_of
from melee_battles import battle, curse

from crucible.feats.achievements import ACHIEVEMENTS, NEEDS, done
from crucible.melee.fought import Fought
from crucible.melee.model import Enemy, Rolled, Side
from crucible.melee.save import Save

SEEN = frozenset(NEEDS.values())
CURSED = Rolled(1, 7, "moderate", 0, Side.ALONE, (Enemy("Civ 0", (curse(), curse(), curse())),))

MET: dict[str, Fought] = {
    "untouched": fought({"buildings_lost": 0}),
    "frugal": fought({"units_lost": 39}),
    "common_folk": fought({"most_unique_units": 0}),
    "royal_hunt": fought(rolled=replace(battle(), goal="king")),
    "faithful": fought({"relics": 1}),
    "two_fronts": fought(rolled=battle(enemies=3)),
    "lightning": fought(length=25 * 60),
    "late_to_the_feast": fought({"age": 2}),
    "accursed": fought(rolled=CURSED),
    "one_against_all": fought(rolled=battle(enemies=7)),
    "against_the_world": fought(rolled=battle(enemies=7, difficulty="extreme")),
}
NOT_MET: dict[str, Fought] = {
    "untouched": fought({"buildings_lost": 1}),
    "frugal": fought({"units_lost": 40}),
    "common_folk": fought({"most_unique_units": 1}),
    "royal_hunt": fought(rolled=replace(battle(), goal="king"), won=False),
    "faithful": fought({"relics": 0}),
    "two_fronts": fought(rolled=battle(enemies=2)),
    "lightning": fought(length=25 * 60 + 1),
    "late_to_the_feast": fought({"age": 3}),
    "accursed": fought(rolled=CURSED, defeated=(False,)),
    "one_against_all": fought(rolled=battle(enemies=6)),
    "against_the_world": fought(rolled=battle(enemies=7, difficulty="hardest")),
}


@pytest.mark.parametrize("name", MET)
def test_a_battle_meets_its_condition_or_not(name: str) -> None:
    assert name in done(save_of(MET[name]), SEEN)
    assert name not in done(save_of(NOT_MET[name]), SEEN)


@pytest.mark.parametrize("name", ["untouched", "frugal", "common_folk", "faithful", "lightning", "late_to_the_feast"])
def test_a_battle_that_told_no_number_meets_nothing_that_asks_for_one(name: str) -> None:
    assert name not in done(save_of(fought()), SEEN)
    assert name not in done(save_of(fought({})), SEEN)


def test_the_first_crown_is_a_finished_run() -> None:
    assert "first_crown" not in done(Save())
    assert "first_crown" in done(Save(runs_finished=1))


def test_every_achievement_has_a_condition_that_a_test_shows() -> None:
    assert {each.id for each in ACHIEVEMENTS} == {*MET, "first_crown"}


def test_a_number_that_no_match_has_shown_meets_nothing() -> None:
    assert "frugal" not in done(save_of(MET["frugal"]), frozenset())
