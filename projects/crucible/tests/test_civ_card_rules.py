"""What holds for the card of every piece, in every version."""

from dataclasses import replace

import pytest

from crucible.civs.kinds import Kinds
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


def test_no_piece_turns_villagers_into_more_than_one_kind_of_unit() -> None:
    kinds = Kinds(CATALOGUE.groups)
    for piece, effect in ALONE:
        if effect.do != "villagers_to_units":
            continue
        names = {name.removeprefix("Elite ").split(" (")[0] for name in kinds.of(effect).names}
        assert len(names) == 1, f"{piece.key}: {sorted(names)}"


def test_the_revolution_opens_with_villagers_and_then_comes_again() -> None:
    improved, perfect = (card("burgundians/flemish_revolution", each) for each in ("improved", "perfect"))
    assert "50 Villagers" in improved
    assert "again" not in improved
    assert "50 Villagers" in perfect
    assert "again" in perfect
    assert "+25%" not in perfect


# The older Crucible says "free and instant" for these, or that they research instantly. bulgarians/free_militia is one
# too, but waits: it is the trap of a bench match, which proves nothing once the piece differs from what it was given.
INSTANT = (
    "bohemians/free_mining",
    "burmese/free_lumber",
    "byzantines/free_town_watch",
    "franks/free_mill_techs",
    "koreans/free_armour_and_towers",
    "magyars/free_forging",
    "malay/free_infantry_armour",
    "muisca/free_trade_techs",
    "slavs/free_barracks_extras",
    "tatars/free_thumb_ring",
    "teutons/free_murder_holes",
    "turks/armoured_scouts",
    "turks/cheap_gunpowder_research",
    "vietnamese/free_conscription",
    "vikings/free_wheelbarrow",
    "wu/free_ship_upgrades",
)


@pytest.mark.parametrize("key", INSTANT)
def test_research_that_the_game_gives_at_once_takes_no_time(key: str) -> None:
    effects = CATALOGUE.piece(key).versions["normal"]
    free = {name for e in effects if e.do == "techs_cost" and e.value == 0 for name in e.technologies}
    at_once = {name for e in effects if e.do == "techs_time" and e.value == 0 for name in e.technologies}
    assert free
    assert free == at_once
    assert "research cost and instant research: " in card(key)
    assert "Instant research:" not in card(key)


def test_timurid_siegecraft_brings_the_flaming_camel_in_every_version() -> None:
    piece = CATALOGUE.piece("tatars/timurid_siegecraft")
    for effects in piece.versions.values():
        assert any(effect.do == "train" and "Flaming Camel" in effect.on for effect in effects)
