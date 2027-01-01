"""What a version of a civilization costs, and what the upgrades of the Crown Shop open in it."""

from collections.abc import Sequence

import pytest

from crucible.civs.load import load as load_pieces
from crucible.complexity.allowed import refused
from crucible.complexity.cost import over, room, short, total
from crucible.complexity.levels import Levels
from crucible.complexity.load import load
from crucible.complexity.stands import Stands

PIECES = load_pieces()
PRICES = load()
MOST = Levels(
    unique_techs=5, civ_bonuses=3, team_bonus=3, second_guard=1, twice_blessed=2, finer_pieces=2, grand_design=3
)


def own(key: str, version: str = "normal", age: str = "", *, twice: bool = False) -> Stands:
    piece = PIECES.piece(key)
    return Stands(piece, piece, version, age, twice=twice)


def put(base: str, key: str, version: str = "normal", age: str = "", *, twice: bool = False) -> Stands:
    return Stands(PIECES.piece(key), PIECES.piece(base), version, age, twice=twice)


def added(key: str, version: str = "normal") -> Stands:
    return Stands(PIECES.piece(key), None, version)


def cost(key: str) -> int:
    return PRICES.costs[key]


def test_a_swapped_and_an_added_piece_cost_the_same_and_the_own_one_pays_nothing_back() -> None:
    swapped = [put("britons/longbowman", "franks/throwing_axeman")]
    beside = [own("britons/longbowman"), added("franks/throwing_axeman")]

    assert total(PRICES, Levels(), swapped) == cost("franks/throwing_axeman")
    assert total(PRICES, Levels(), beside) == total(PRICES, Levels(), swapped)
    assert total(PRICES, Levels(), [own("britons/longbowman")]) == 0


def test_a_higher_version_takes_its_extra_on_top_of_its_piece() -> None:
    key = "franks/foragers"

    for version in ("improved", "perfect"):
        borrowed = [put("britons/shepherds", key, version)]
        assert total(PRICES, Levels(), borrowed) == cost(key) + PRICES.extras[key][version]


@pytest.mark.parametrize("version", ["normal", "improved", "perfect"])
def test_a_piece_in_its_own_civilization_is_free_in_every_version(version: str) -> None:
    natives = [own("britons/shepherds", version), own("britons/warwolf", version), own("britons/range_work", version)]

    assert total(PRICES, Levels(), natives) == 0


def test_a_bonus_that_counts_twice_takes_its_price_once_more() -> None:
    assert total(PRICES, MOST, [own("britons/shepherds", twice=True)]) == cost("britons/shepherds")
    twice = [put("britons/shepherds", "franks/foragers", twice=True)]
    assert total(PRICES, MOST, twice) == 2 * cost("franks/foragers")


def test_grand_design_gives_twenty_for_each_level() -> None:
    base = room(PRICES, Levels(), "Britons")

    assert [room(PRICES, Levels(grand_design=level), "Britons") - base for level in range(4)] == [0, 20, 40, 60]


def test_only_a_change_that_goes_further_over_the_room_is_refused() -> None:
    said = short(before=30, after=60, room=50)

    assert "30" in said
    assert "20" in said
    assert short(before=30, after=50, room=50) == ""
    assert short(before=70, after=60, room=50) == ""  # Cheaper, though still over.
    assert short(before=70, after=70, room=50) == ""
    assert " 0 " in short(before=70, after=80, room=50)
    assert over(50, 50) == ""
    assert "60" in over(60, 50)


UNIT = put("britons/longbowman", "franks/throwing_axeman")
CASTLE = put("britons/yeomen", "franks/ordonnance_companies")
IMPERIAL = put("britons/warwolf", "franks/chivalry")
BONUSES = [
    put("britons/shepherds", "franks/foragers"),
    put("britons/cheap_town_centers", "franks/mounted_hp"),
    put("britons/archer_range", "franks/cheap_castles"),
]
TEAM = put("britons/range_work", "franks/knight_sight")
KEPT_TEAM = own("britons/range_work")
ADDED_TEAM = added("franks/knight_sight")
EXCHANGED = [own("britons/yeomen", age="imperial"), own("britons/warwolf", age="castle")]
TWO_CASTLE = [own("britons/yeomen"), own("britons/warwolf", age="castle")]


@pytest.mark.parametrize(
    ("name", "least", "stands"),
    [
        ("unique_techs", 1, [CASTLE]),
        ("unique_techs", 2, [IMPERIAL]),
        ("unique_techs", 3, [CASTLE, IMPERIAL]),
        ("unique_techs", 4, EXCHANGED),
        ("unique_techs", 5, TWO_CASTLE),
        ("civ_bonuses", 1, BONUSES[:1]),
        ("civ_bonuses", 2, BONUSES[:2]),
        ("civ_bonuses", 3, BONUSES),
        ("team_bonus", 1, [TEAM]),
        ("team_bonus", 2, [KEPT_TEAM, ADDED_TEAM]),
        ("team_bonus", 3, [TEAM, added("goths/barracks_work")]),
        ("second_guard", 1, [own("britons/longbowman"), added("franks/throwing_axeman")]),
        ("twice_blessed", 1, [own("britons/shepherds", twice=True)]),
        ("twice_blessed", 2, [put("britons/shepherds", "franks/foragers", twice=True)]),
    ],
)
def test_each_upgrade_opens_its_part_from_its_level_on(name: str, least: int, stands: Sequence[Stands]) -> None:
    others = {"civ_bonuses": 1} if name == "twice_blessed" else {}

    assert refused(Levels(**others, **{name: least - 1}), stands)
    assert refused(Levels(**others, **{name: least}), stands) == ""


def test_the_second_guard_stands_beside_the_own_slot_which_can_still_be_swapped() -> None:
    stands = [UNIT, added("goths/huskarl")]

    assert refused(Levels(), stands)
    assert refused(Levels(second_guard=1), stands) == ""


@pytest.mark.parametrize("own_tech", ["mongols/drill", "saracens/counterweights"])
def test_a_civilization_that_lacks_its_castle_tech_in_our_data_says_so(own_tech: str) -> None:
    assert "Castle Age tech" in refused(Levels(), [put(own_tech, "franks/chivalry")])


def test_without_upgrades_only_the_unique_unit_is_swapped() -> None:
    assert refused(Levels(), [UNIT]) == ""
    for stands in (CASTLE, BONUSES[0], TEAM):
        assert refused(Levels(), [stands])


@pytest.mark.parametrize(
    "stands",
    [
        [UNIT, put("goths/huskarl", "franks/throwing_axeman")],
        [added("franks/throwing_axeman"), added("goths/huskarl")],
        [added("franks/foragers")],
        [added("franks/chivalry")],
        [TEAM, added("goths/barracks_work"), added("franks/knight_sight")],
        [own("britons/shepherds", twice=True), own("britons/archer_range", twice=True)],
        [own("britons/longbowman", twice=True)],
    ],
)
def test_what_no_level_opens(stands: Sequence[Stands]) -> None:
    assert refused(MOST, stands)
