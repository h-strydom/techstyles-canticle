"""What holds for the card of every piece, in every version."""

from dataclasses import replace

import pytest

from crucible.civs.load import load
from crucible.civs.model import Effect, Piece
from crucible.civs.page import page
from crucible.civs.parts import TEAM
from crucible.civs.words import Words

CATALOGUE = load()
WORDS = Words(CATALOGUE)
MARK = TEAM.strip()
# Written out here, so that the test does not ask the code what a building is.
BUILDINGS = {
    "@all_buildings",
    "@walls",
    "@towers",
    "@castles",
    "@docks",
    "@drop_sites",
    "Castle",
    "Town Center",
    "House",
    "Blacksmith",
    "University",
    "Monastery",
    "Fortified Church",
    "Market",
    "Barracks",
    "Archery Range",
    "Stable",
    "Siege Workshop",
}
EVERY = [(p, v) for p in CATALOGUE.pieces.values() for v in p.versions]
ALONE = [(p, e) for p, v in EVERY for e in p.versions[v]]


def card(key: str, version: str = "normal") -> str:
    return WORDS.card(CATALOGUE.piece(key), version)


def alone(piece: Piece, effect: Effect) -> str:
    """Give the card of a piece that did only this."""
    return WORDS.card(replace(piece, versions={"normal": (effect,)}), "normal")


def test_every_effect_on_a_technology_speaks_of_research() -> None:
    said = {alone(p, e).split(" Age). ")[-1].split(". Only")[0] for p, e in ALONE if e.technologies}
    assert [each for each in said if "research" not in each.lower()] == []


def test_every_training_time_of_units_is_said_as_training_speed() -> None:
    for piece, effect in ALONE:
        if effect.stat != "train_time":
            continue
        said = alone(piece, effect)
        wanted = "build time" if set(effect.on) <= BUILDINGS else "training speed"
        assert wanted in said, said


def test_every_team_effect_and_only_those_carries_the_mark() -> None:
    for piece, effect in ALONE:
        assert (MARK in alone(piece, effect)) == (effect.team or piece.slot == "team"), piece.key


def test_a_card_with_own_and_team_effects_marks_only_the_team_parts() -> None:
    said = card("cumans/cuman_mercenaries", "perfect")
    team, own = (next(each for each in said.split("; ") if word in each) for word in ("free", "hit points"))
    assert MARK in team
    assert MARK not in own


def test_the_page_keeps_the_mark_of_a_unique_technology() -> None:
    assert MARK in page(CATALOGUE).split("Kasbah", 1)[1].split("</tr>", 1)[0]


@pytest.mark.parametrize(
    ("key", "version"),
    [
        ("romans/busy_villagers", "normal"),
        ("romans/busy_villagers", "perfect"),
        ("celts/lumberjacks", "perfect"),
    ],
)
def test_villagers_who_work_faster_also_build_and_repair_faster(key: str, version: str) -> None:
    said = card(key, version)
    assert "gather rate" in said
    assert "build time" in said
    assert "repair speed" in said


def test_armour_against_buildings_is_said_as_less_bonus_damage_taken() -> None:
    said = card("chinese/great_wall", "perfect")
    assert "armour against" not in said
    assert "-5 bonus damage taken" in said


def test_the_lists_name_each_of_their_members_once() -> None:
    assert "Helepolis" in card("ethiopians/torsion_engines")
    assert card("gurjaras/camel_elephant_train", "improved").split(". Only")[0].count("Camel Scout") <= 1
    assert "Fortified Churches" in card("bohemians/cheap_blacksmith", "improved")


@pytest.mark.parametrize(
    ("key", "version", "said"),
    [
        ("poles/winged_hussar", "normal", "Winged Hussar upgrade"),
        ("turks/cheap_gunpowder_research", "normal", "Bombard Tower upgrade"),
        ("jurchens/early_engineers", "normal", "Research 1 age earlier: Siege Engineers"),
        ("teutons/hard_to_convert", "perfect", "2x conversion resistance"),
        ("tupi/curare", "perfect", "2x lasting damage"),
    ],
)
def test_a_card_says_the_research_and_the_number(key: str, version: str, said: str) -> None:
    assert said in card(key, version)
