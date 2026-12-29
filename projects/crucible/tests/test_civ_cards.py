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
        ("jurchens/careful_fire", "normal", "hurt your own side 50% less"),
        ("jurchens/careful_fire", "perfect", "never hurt your own side"),
        ("maya/long_lasting", "normal", "Your resources last 15% longer"),
        ("saracens/strong_transports", "normal", "room to garrison +100%"),
        ("wei/villagers_for_upgrades", "normal", "Villagers: you get 1 free for each of the Economic upgrades"),
        ("tatars/town_center_sheep", "normal", "Sheep: 2 come with each new Town Center from the Castle Age"),
        ("sicilians/first_crusade", "normal", "Serjeant: 5 appear at each Town Center that you have"),
        ("saxons/building_gifts", "normal", "each one that you build brings 35 food"),
        ("portuguese/foragers_bring_wood", "normal", "also gather a little wood"),
        ("vietnamese/centres_seen", "normal", "the enemy's Town Center"),
        ("shu/coiled_serpent_array", "normal", "more hit points when they stand together"),
        ("tupi/curare", "perfect", "doing harm for a while, twice as much"),
        ("magyars/corvinian_army", "normal", "pay no gold"),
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


def test_what_lasts_longer_is_gathered_as_much_slower() -> None:
    # The game lowers the work rate so that the income per minute stays the same.
    for piece in CATALOGUE.pieces.values():
        for effects in piece.versions.values():
            for each in (e for e in effects if e.do == "lasts_longer"):
                assert each.times == pytest.approx(1 / (each.value or 1), abs=0.005)
    assert "gathered more slowly" in Words(CATALOGUE).card(CATALOGUE.piece("tatars/long_livestock"), "normal")


def test_soldiers_do_not_work_for_their_food() -> None:
    card = Words(CATALOGUE).card(CATALOGUE.piece("wei/tuntian"), "normal")
    assert card.endswith("All military units: bring in a little food over time")


@pytest.mark.parametrize(
    "clumsy",
    ["work rate", "time between attacks", "projectiles", "2 times as far", "3 times as far", "shown on your map"],
)
def test_no_card_speaks_like_the_data(clumsy: str) -> None:
    cards = [Words(CATALOGUE).card(p, v) for p in CATALOGUE.pieces.values() for v in p.versions]
    assert [each for each in cards if clumsy in each] == []


@pytest.mark.parametrize(
    ("key", "version", "said"),
    [
        ("berbers/ship_speed", "normal", "Trade Cog: bring 10% more gold"),
        ("franks/foragers", "normal", "Foragers: gather 15% faster"),
        ("bulgarians/smith_work", "normal", "Blacksmith: research 80% faster"),
        ("goths/barracks_work", "normal", "Barracks: train and research 20% faster"),
        ("poles/lechitic_legacy", "normal", "Scout-line: also hurt enemies beside the target"),
        ("armenians/cilician_fleet", "normal", "Demolition Ships: blast radius +20%"),
        ("armenians/galley_projectile", "normal", "Galley-line and Dromon: shoot 1 more with each attack"),
        ("japanese/yasama", "normal", "Towers: shoot 2 more arrows, also with nobody inside"),
        ("teutons/roomy_defences", "normal", "Town Center: shoot up to 5 more arrows when full"),
        ("teutons/far_healing", "normal", "Monks: heal from twice as far"),
        ("vietnamese/centres_seen", "normal", "You see the enemy's Town Center on your map from the start"),
        ("burmese/relics_visible", "normal", "You see every Relic on your map from the start"),
        ("wei/villagers_for_upgrades", "normal", "1 free for each of the Economic upgrades that you research"),
    ],
)
def test_cards_say_what_happens(key: str, version: str, said: str) -> None:
    assert said in Words(CATALOGUE).card(CATALOGUE.piece(key), version)


@pytest.mark.parametrize(
    ("key", "said"),
    [
        ("armenians/cheap_mule_carts", "Only of use to Armenians and Georgians."),
        ("burmese/elephant_armour", "Only of use to the 6 civilizations that have the Battle Elephant-line."),
        ("persians/savar", "Only for a civilization that has the Knight-line."),
        ("romans/legionary", "Only for a civilization that has the Militia-line."),
        ("poles/winged_hussar", "Only for a civilization that has the Scout-line."),
    ],
)
def test_a_card_that_is_of_use_to_few_says_to_whom(key: str, said: str) -> None:
    assert said in Words(CATALOGUE).card(CATALOGUE.piece(key), "normal")


def test_a_card_that_most_can_use_has_no_such_note() -> None:
    assert "Only" not in Words(CATALOGUE).card(CATALOGUE.piece("franks/foragers"), "normal")
