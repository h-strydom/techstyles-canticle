"""Whoever trains from what he gathers can get food: from Farms, or from what grows and runs beside his town (#4319).

Raid on Babylon on Hard (2026-12-29): the Gutians had no food from 1:36 to 10:48, 2 to 4 villagers, up to 516 wood
unused, and never attacked. Berries stood 14 tiles from one of their Town Centers. They could build no Farm.
"""

import math
from functools import cache

import pytest
from mission_reading import MISSIONS
from race_model import waves

from ror_missions.army_defaults import with_army
from ror_missions.comfort import switched_on
from ror_missions.kept import load
from ror_missions.layout import wanted
from ror_missions.limits import price
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.originals import Original, Player
from ror_missions.settings import SHARES, Settings, all_settings, rome_id

GUTIANS = "reign-of-the-hittites-2"
FOOD_IN = {"Berry Bush": 150, "Gazelle": 150, "Elephant": 400, "Shore Fish": 250}  # Of the original. Not measured.
AT_HAND = 12  # Tiles from a place to bring food. The Gutians found none of theirs, the nearest at 13.
WITHIN, ENOUGH = 30, 3000  # The walk with a load that town.per allows, and the food that must lie that near.
STONE = "He starts in the Stone Age and cannot build a Farm. Enough grows beside his town."
RICH = "Enough grows beside his town for the mission, so his sheet asks for no Market. To be seen in the game."
# Who has no Farm, and why that is right.
BY_THE_MAP = {
    ("glory-of-greece-1", "3"): STONE,
    ("glory-of-greece-1", "4"): STONE,
    ("glory-of-greece-2", "2"): RICH,
    ("glory-of-greece-3", "3"): RICH,
    ("reign-of-the-hittites-1", "3"): STONE,
    ("yamato-4", "3"): "The original switches his Market off, so he can build no Farm. Enough grows beside his town.",
    ("yamato-6", "3"): RICH,
}


@cache
def _built(mission: str) -> tuple[Original, Original]:
    original = load(MISSIONS[mission])
    return original, wanted(original, mission, switched_on())


def _eats(mission: str, number: str) -> bool:
    """Say whether he has a town and trains something that costs food. Ships cost wood alone."""
    his = all_settings()[mission][number]
    return "town" in his and any(price(rome_id(kind))[0] for kind in his.get("trains", {}))


def _farms(player: Player, his: Settings) -> bool:
    """Say whether he has Farms or can build them: a Market, from the Tool Age on."""
    standing = [object_name(thing.kind) for thing in player.objects]
    army = with_army(his, player).get("army", [])
    asked = {*standing, *his.get("town", {}).get("builds", {})}
    asked |= {name for step in army for name in step.get("builds", {})}
    old_enough = player.age != "Stone Age" or "Tool Age" in his.get("town", {}).get("ages", {})
    return "Farm" in standing or ("Market" in asked and old_enough)


TOWNS = [
    (mission, number) for mission, players in all_settings().items() for number in players if _eats(mission, number)
]


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_he_has_farms_or_enough_beside_his_town(mission: str, number: str) -> None:
    original, built = _built(mission)
    player = built.players[int(number) - 1]
    farms = _farms(player, all_settings()[mission][number])
    assert farms != ((mission, number) in BY_THE_MAP), "He needs Farms, or an entry with the reason, and not both."
    if farms:
        return
    drops = [t for t in player.objects if object_name(t.kind) in ("Town Center", "Granary", "Storage Pit")]
    food = [
        (min(math.dist((thing.x, thing.y), (drop.x, drop.y)) for drop in drops), FOOD_IN[name])
        for thing in original.neutral
        if (name := object_name(thing.kind)) in FOOD_IN
    ]
    assert min(far for far, _ in food) <= AT_HAND
    assert sum(amount for far, amount in food if far <= WITHIN) >= ENOUGH


def test_every_entry_is_of_a_town() -> None:
    assert set(BY_THE_MAP) <= set(TOWNS)


def _gutians(level: str, food: int, villagers: int) -> list[tuple[float, int]]:
    """Give the minute and size of each wave, when nothing that grows or runs comes in."""
    original, built = _built(GUTIANS)
    his, player = all_settings()[GUTIANS]["5"], built.players[4]
    names = [object_name(thing.kind) for thing in player.objects]
    town = his.get("town", {})
    start = {
        **{"food": food + town.get("food", 0), "wood": original.players[4].wood + town.get("wood", 0)},
        **{"villagers": villagers, "farms": 0, "markets": 0, "granaries": names.count("Granary")},
        "soldiers": max(0, names.count("Axeman") - his.get("guards", 0)) if food else 0,  # Seen: all five were dead.
    }
    return waves(his, level, start, script_for(built, GUTIANS, 5), minutes=40)


@pytest.mark.parametrize("level", SHARES)
@pytest.mark.parametrize(("food", "villagers"), [(300, 2), (0, 2), (0, 4)])
def test_the_gutians_send_their_small_waves(level: str, food: int, villagers: int) -> None:
    """300 food is what is left after their Battle Axe. With none left and nobody at arms, as seen, it still comes."""
    first = {"standard": 18, "moderate": 12, "hard": 9}[level]
    sent = _gutians(level, food, villagers)
    assert sent, "no wave at all"
    assert sent[0][0] <= first + (3 if food else 6)
    assert len(sent) >= 3
    assert max(size for _, size in sent) <= {"standard": 4, "moderate": 6, "hard": 8}[level]


CAMP = 40  # Tiles from a place to bring things. So far town.per looks for a mine and builds a Storage Pit.
FOREST = frozenset({10, 13, 19, 20, 35, 36, 37})  # The ground on which the trees of a wood stand.
SINGLE_TREE = 411  # The kind of most trees that stand by themselves.


@pytest.mark.parametrize(("mission", "number"), [(m, n) for m, players in all_settings().items() for n in players])
def test_wood_and_gold_lie_near_whoever_trains_with_them(mission: str, number: str) -> None:
    his = all_settings()[mission][number]
    if "town" not in his or not his.get("trains"):
        return
    original, built = _built(mission)
    player = built.players[int(number) - 1]
    drops = [
        (thing.x, thing.y)
        for thing in player.objects
        if object_name(thing.kind) in ("Town Center", "Granary", "Storage Pit")
    ]

    def near(x: float, y: float) -> bool:
        return any(math.dist((x, y), drop) <= CAMP for drop in drops)

    trees = sum(
        near(place % original.width + 0.5, place // original.width + 0.5)
        for place, ground in enumerate(original.terrain)
        if ground in FOREST
    )
    assert trees + sum(near(t.x, t.y) for t in original.neutral if t.kind == SINGLE_TREE) >= 20
    if any(price(rome_id(kind))[3] for kind in his.get("trains", {})):
        assert any(near(t.x, t.y) for t in original.neutral if object_name(t.kind) == "Gold Mine")
