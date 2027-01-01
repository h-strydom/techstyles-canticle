"""What a higher version takes follows what it adds to the numbers of Normal."""

import math
from dataclasses import replace

import pytest

from crucible.civs.ladder import strengths
from crucible.civs.load import load as load_catalogue
from crucible.complexity.cost import total
from crucible.complexity.growth import growth
from crucible.complexity.levels import Levels
from crucible.complexity.load import load, load_extra_corrections
from crucible.complexity.stands import Stands
from crucible.complexity.work_out import extras

CATALOGUE = load_catalogue()
PRICES = load()
FLOORS = {"improved": 10, "perfect": 20}


def higher() -> set[tuple[str, str]]:
    return {
        (key, version) for key, piece in CATALOGUE.pieces.items() for version in piece.versions if version in FLOORS
    }


def test_every_higher_version_takes_at_least_its_floor_and_perfect_no_less_than_improved() -> None:
    assert {(key, version) for key, found in PRICES.extras.items() for version in found} == higher()
    for key, found in PRICES.extras.items():
        assert all(extra >= FLOORS[version] for version, extra in found.items()), key
        assert found.get("perfect", 100) >= found.get("improved", 0), key


def test_the_written_extras_are_what_the_rule_and_the_corrections_give() -> None:
    assert PRICES.extras == extras(CATALOGUE, PRICES.costs, load_extra_corrections())


def test_a_correction_of_an_extra_names_a_version_and_says_why() -> None:
    found = load_extra_corrections()

    assert {tuple(each.split(":")) for each in found} <= higher()
    assert all(each.reason.strip() for each in found.values())


@pytest.mark.parametrize(
    ("key", "version", "times"),
    [
        ("goths/extra_population", "improved", 2),  # 10 to 20
        ("goths/extra_population", "perfect", 5),  # 10 to 50
        ("byzantines/building_hp", "perfect", 2),  # 40% to 80%, in the last age
        ("goths/cheap_infantry", "improved", 1),  # the last value from the start
        ("vikings/cheap_warships", "normal", 1),
    ],
)
def test_the_number_is_compared_where_it_ends(key: str, version: str, times: float) -> None:
    piece = CATALOGUE.piece(key)

    assert growth(CATALOGUE, piece, version) == pytest.approx(times, abs=0.01)


@pytest.mark.parametrize(
    ("key", "version", "number"),
    [
        ("britons/shepherds", "perfect", 1),  # the same number for more villagers
        ("muisca/free_trade_techs", "improved", 1),  # free for twice as many technologies
        ("aztecs/military_train", "perfect", 2),  # twice the number, and for more
    ],
)
def test_a_wider_list_of_targets_counts_as_growth(key: str, version: str, number: int) -> None:
    assert growth(CATALOGUE, CATALOGUE.piece(key), version) > number


def test_a_number_that_grows_beside_a_larger_one_counts() -> None:
    # The walls are built twice as fast as before, beside the Town Center that stays at its larger number.
    assert growth(CATALOGUE, CATALOGUE.piece("sicilians/quick_fortifications"), "improved") > 1


def test_two_lists_that_name_one_thing_give_it_once() -> None:
    effects = CATALOGUE.piece("vietnamese/tough_archers").versions["perfect"]
    found = strengths(CATALOGUE, effects)

    assert max(found.values()) == pytest.approx(math.log(1.4))


def test_a_version_that_adds_five_times_the_number_takes_four_times_the_cost_more() -> None:
    assert PRICES.extras["goths/extra_population"]["perfect"] == 4 * PRICES.costs["goths/extra_population"]


@pytest.mark.parametrize(
    ("finer", "extras", "taken"),
    [
        (0, (30, 60), (30, 60)),
        (1, (30, 60), (23, 45)),  # a quarter off, rounded up
        (2, (30, 60), (15, 30)),
        (1, (10, 20), (8, 15)),
        (2, (10, 20), (5, 10)),
        (2, (10, 9), (5, 5)),  # never below 5
    ],
)
def test_finer_pieces_lowers_an_extra_and_never_takes_it_away(
    finer: int, extras: tuple[int, int], taken: tuple[int, int]
) -> None:
    piece = CATALOGUE.piece("goths/extra_population")
    prices = replace(load(), extras={piece.key: {"improved": extras[0], "perfect": extras[1]}})
    levels = Levels(finer_pieces=finer)

    place = CATALOGUE.piece("britons/shepherds")
    cost = prices.costs[piece.key]
    found = [total(prices, levels, [Stands(piece, place, version)]) - cost for version in ("improved", "perfect")]

    assert tuple(found) == taken
