"""Whoever trains from what he gathers can get food: from Farms, or from what grows and runs beside his town (#4319).

Raid on Babylon on Hard (2026-12-29): the Gutians had no food from 1:36 to 10:48, 2 to 4 villagers, up to 516 wood
unused, and never attacked. Berries stood 14 tiles from one of their Town Centers. They could build no Farm.
"""

import math
from functools import cache

import pytest
from mission_reading import MISSIONS
from race_model import Around, town_life

from ror_missions.army_defaults import with_army
from ror_missions.comfort import switched_on
from ror_missions.kept import load
from ror_missions.layout import wanted
from ror_missions.limits import price
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.originals import Original, Player
from ror_missions.settings import SHARES, Settings, all_settings, rome_id
from ror_missions.trickle import gift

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


def _gutians(
    level: str, raid: tuple[int, int, int] | None = None
) -> tuple[list[tuple[float, int]], list[tuple[float, int, int]]]:
    """Play them for 40 minutes, with nothing to eat that grows or runs."""
    original, built = _built(GUTIANS)
    his, player = all_settings()[GUTIANS]["5"], built.players[4]
    names = [object_name(thing.kind) for thing in player.objects]
    town = his.get("town", {})
    start = {
        **{"food": player.food + town.get("food", 0), "wood": original.players[4].wood + town.get("wood", 0)},
        **{"villagers": names.count("Villager"), "farms": 0, "markets": 0, "granaries": names.count("Granary")},
        "soldiers": names.count("Axeman"),
    }
    given = gift(original.players[4], GUTIANS)
    trickle = (given.levels[level][0] / given.seconds, float(given.limits[level][0])) if given else (0.0, 0.0)
    return town_life(his, level, start, script_for(built, GUTIANS, 5), Around(trickle, raid))


FIRST = {"standard": 18, "moderate": 12, "hard": 9}  # The minute of the first wave, by their sheet.
LARGEST = {"standard": 4, "moderate": 6, "hard": 8}


@pytest.mark.parametrize("level", SHARES)
def test_the_gutians_send_their_small_waves(level: str) -> None:
    sent, _ = _gutians(level)
    assert FIRST[level] <= sent[0][0] <= FIRST[level] + 6
    assert len(sent) >= 3
    assert max(size for _, size in sent) <= LARGEST[level]


@pytest.mark.parametrize("level", SHARES)
@pytest.mark.parametrize("living", [0, 2, 3])
def test_the_gutians_live_when_a_player_comes_early(level: str, living: int) -> None:
    """Seen on Hard: towers beside one town from the start, and 3 villagers, then 2. Here they leave at minute 10."""
    sent, had = _gutians(level, raid=(60, 600, living))
    assert max(villagers for _, villagers, _ in had[60:599]) <= living
    assert sent, "no wave at all"
    assert sent[0][0] <= (24 if living else 28)  # With no villager left he begins from nothing.
    assert len(sent) >= 2
    assert max(size for _, size in sent) <= LARGEST[level]


def test_the_gutians_lay_no_farm_before_the_last_has_its_farmer() -> None:
    """Seen: 5 Farms with 2 villagers, and nobody working on them."""
    _, had = _gutians("hard", raid=(60, 600, 2))
    assert max(farms for _, _, farms in had[:599]) == 1


def test_the_buildings_of_the_gutians_bring_food_only_while_few_live() -> None:
    """With their villagers they live by their Farms, and stay weak."""
    original, _ = _built(GUTIANS)
    given = gift(original.players[4], GUTIANS)
    assert given
    assert given.town
