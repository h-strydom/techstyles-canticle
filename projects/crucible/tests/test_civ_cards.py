"""Cards and data of pieces that a review found saying or holding something else than they should."""

import pytest

from crucible.civs.load import load
from crucible.civs.words import Words

CATALOGUE = load()
WORDS = Words(CATALOGUE)


def card(key: str, version: str = "normal") -> str:
    return WORDS.card(CATALOGUE.piece(key), version)


@pytest.mark.parametrize(
    ("key", "version", "said"),
    [
        ("gurjaras/mounted_bonus_damage", "normal", "+20/30/40%"),
        ("chinese/cheap_techs", "normal", "5/10/15% less from the Feudal/Castle/Imperial Age"),
        ("berbers/villager_speed", "normal", "+5/10% from the Dark/Feudal Age"),
        ("danes/food_dropoff", "improved", "5% more of every resource"),
        ("danes/hamask", "perfect", "twice as strongly"),
        ("bengalis/elephant_resist", "normal", "25% less bonus damage"),
        ("britons/yeomen", "normal", "Castle Age"),
        ("britons/range_work", "normal", "You and your allies"),
        ("berbers/kasbah", "perfect", "25% faster"),
        ("berbers/kasbah", "normal", "your whole team"),
        ("cumans/feudal_town_center", "perfect", "as many"),
        ("inca/free_llama", "normal", "extra: Llama"),
        ("byzantines/monk_heal", "normal", "Monks: heal 100% faster"),
        ("celts/stronghold", "improved", "heal all your military units"),
        ("armenians/church_relic", "improved", "Your first Monastery holds"),
    ],
)
def test_a_card_says_it(key: str, version: str, said: str) -> None:
    assert said in card(key, version)


def test_no_card_names_a_thing_twice_or_writes_all_in_the_middle() -> None:
    for piece in CATALOGUE.pieces.values():
        for version in piece.versions:
            said = card(piece.key, version)
            assert "Trade Cart, Trade Cart" not in said
            assert "your All" not in said
            assert "  " not in said
            assert not said.endswith(" ")


def effects(key: str, version: str = "normal") -> list[tuple[str, str, tuple[str, ...], float | None]]:
    return [(e.do, e.stat, e.on, e.value) for e in CATALOGUE.piece(key).versions[version]]


def test_greek_fire_names_the_tower_and_not_the_gate() -> None:
    assert ("add", "blast_width", ("Bombard Tower",), 0.5) in effects("byzantines/greek_fire")
    assert ("add", "blast_width", ("Dromon",), 0.2) in effects("byzantines/greek_fire")


def test_unique_technologies_have_the_age_of_the_game() -> None:
    assert CATALOGUE.piece("hindustanis/grand_trunk_road").age == "castle"
    assert CATALOGUE.piece("hindustanis/shatagni").age == "imperial"


def test_attacks_against_buildings_name_the_class_of_the_game() -> None:
    for key in ("goths/infantry_vs_buildings", "hindustanis/raider_vs_buildings"):
        for each in CATALOGUE.piece(key).versions.values():
            assert {e.damage_class for e in each} == {"standard buildings"}


def test_ethiopian_foot_archers_leave_the_skirmishers_out() -> None:
    assert CATALOGUE.piece("ethiopians/archer_rate").versions["normal"][0].but == ("@skirmishers",)
