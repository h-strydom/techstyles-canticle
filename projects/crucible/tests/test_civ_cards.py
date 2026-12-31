"""Cards and data of pieces that a review found saying or holding something else than they should."""

import re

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
        ("gurjaras/mounted_bonus_damage", "normal", "+20/+30/+40% bonus damage"),
        ("chinese/cheap_techs", "normal", "-5/-10/-15% cost: all technologies, from the Feudal/Castle/Imperial Age"),
        ("berbers/villager_speed", "normal", "+5/+10% movement speed: Villagers, from the Dark/Feudal Age"),
        ("danes/food_dropoff", "improved", "+5% resources per drop-off"),
        ("danes/hamask", "perfect", "2x rising attack"),
        ("bengalis/elephant_resist", "normal", "-25% bonus damage taken"),
        ("britons/yeomen", "normal", "Castle Age"),
        ("britons/range_work", "normal", "(you and your allies)"),
        ("berbers/kasbah", "perfect", "-20% build time: Castles"),
        ("berbers/kasbah", "normal", "(you and your allies)"),
        ("cumans/feudal_town_center", "perfect", "No limit on Town Centers"),
        ("inca/free_llama", "normal", "+1 starting Llama"),
        ("jurchens/careful_fire", "normal", "-50% friendly fire"),
        ("jurchens/careful_fire", "perfect", "No friendly fire"),
        ("maya/long_lasting", "normal", "+15% lasting time: your resources"),
        ("saracens/strong_transports", "normal", "+100% hit points and garrison space"),
        ("wei/villagers_for_upgrades", "normal", "+1 free Villager per research: Economic upgrades"),
        ("tatars/town_center_sheep", "normal", "+2 free Sheep with each new Town Center, from the Castle Age"),
        ("sicilians/first_crusade", "normal", "+5 free Serjeants at each Town Center you have"),
        ("saxons/building_gifts", "normal", "+35 food for each one you build"),
        ("portuguese/foragers_bring_wood", "normal", "A little wood from work"),
        ("vietnamese/centres_seen", "normal", "the enemy's Town Center"),
        ("shu/coiled_serpent_array", "normal", "Extra hit points in a group"),
        ("tupi/curare", "perfect", "2x lasting damage from hits"),
        ("magyars/corvinian_army", "normal", "No gold cost"),
        ("byzantines/monk_heal", "normal", "+100% healing speed: Monks"),
        ("celts/stronghold", "improved", "all your military units"),
        ("armenians/church_relic", "improved", "+1 free Relic: your first Monastery"),
        ("berbers/ship_speed", "normal", "+10% gold: Trade Cogs"),
        ("franks/foragers", "normal", "+15% gather rate: Foragers"),
        ("bulgarians/smith_work", "normal", "+80% research speed: Blacksmiths"),
        ("goths/barracks_work", "normal", "+20% training and research speed: Barracks"),
        ("poles/lechitic_legacy", "normal", "Area damage: Scout-line"),
        ("armenians/cilician_fleet", "normal", "+20% blast radius: Demolition Ships"),
        ("armenians/galley_projectile", "normal", "+1 projectile per attack: Galley-line and Dromon"),
        ("japanese/yasama", "normal", "+2 arrows: Towers, even with nobody inside"),
        ("teutons/roomy_defences", "normal", "+5 arrows when full: Town Centers"),
        ("teutons/far_healing", "normal", "+100% healing range: Monks"),
        ("burmese/relics_visible", "normal", "every Relic"),
        ("malay/quick_ages", "normal", "+67% research speed: Age advances"),
        ("wu/quick_houses", "normal", "-50% build time: Houses"),
    ],
)
def test_a_card_says_it(key: str, version: str, said: str) -> None:
    assert said in card(key, version)


def all_cards() -> list[str]:
    return [card(p.key, v) for p in CATALOGUE.pieces.values() for v in p.versions]


def test_the_number_leads_each_part_of_a_card() -> None:
    late = re.compile(r":[^;.]* [+-]\d")  # a number after who gets it
    assert [each for each in all_cards() if late.search(each.split(" Age). ")[-1])] == []


def test_two_armour_values_of_one_age_stand_as_melee_and_pierce() -> None:
    assert "+1/+2 armour: Knight-line" in card("sicilians/hauberk")


@pytest.mark.parametrize(
    ("key", "names"),
    [
        ("burmese/howdah", "Battle Elephant-line and War Elephant"),
        ("magyars/wolf_killers", ": Villagers"),
    ],
)
def test_a_unit_is_named_once_however_the_data_splits_it(key: str, names: str) -> None:
    said = card(key)
    assert names in said
    assert "Elite " not in said
    assert "(Male)" not in said


@pytest.mark.parametrize("vague", ["foot shooters", "but Scorpions", "(Stable units)", "military buildings:"])
def test_no_card_names_a_list_that_leaves_open_what_is_in_it(vague: str) -> None:
    assert [each for each in all_cards() if vague in each] == []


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
    assert "gathered slower" in Words(CATALOGUE).card(CATALOGUE.piece("tatars/long_livestock"), "normal")


def test_soldiers_do_not_work_for_their_food() -> None:
    card = Words(CATALOGUE).card(CATALOGUE.piece("wei/tuntian"), "normal")
    assert card.endswith("Slow food income: all military units")


@pytest.mark.parametrize(
    "clumsy",
    ["work rate", "time between attacks", "training time", "research time", "carrying room", " armor", " faster"],
)
def test_no_card_speaks_like_the_data(clumsy: str) -> None:
    cards = [Words(CATALOGUE).card(p, v) for p in CATALOGUE.pieces.values() for v in p.versions]
    assert [each for each in cards if clumsy in each] == []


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
