"""What the report of a battle keeps about each player, besides how the battle ends.

The names are those of the save, and the script of a battle gets its lines from this list. Append to it and do not
reorder it: a report says how many it holds, and is read by the start of this list.

A count that only grows is kept as the highest value that was seen, which also gives the peaks, and survives the zeros
of a game that ends. A value of the moment is kept from the last second in which the player was in the game and had
something. An age, and the loss of the last King, is the game second at which it was first seen.
"""

from dataclasses import dataclass
from functools import cache

from crucible.civs.load import load
from crucible.king import KING

_MOST, _NOW, _COUNT, _AGE, _LOST = "most", "now", "count", "age", "lost"
_UNIQUE = "unique"  # the units that only one civilization has, all of them together
_KING, _MARKET = str(KING), "84"  # the numbers of these in the game
_SCRIPT = "script"  # written by the script itself, not by the lines that are made here
# The number of the player who killed this one's King, or 0 where nobody is named. Missing while the King stands.
KILLER = "king_killed_by"
# What the taking of Kings did, the limit of population, and of the kills and razings what a goal cleared away. The
# script finds each by its place behind the killer, so the order is that of its constants.
_BY_THE_SCRIPT = (
    KILLER,
    "king_stock_before",
    "king_stock_after",
    "king_gathered_before",
    "king_gathered_after",
    "king_trickle",
    "population_limit",
    "kills_cleared",
    "razings_cleared",
    "relics_on_map",  # what nobody held in the first second, written for player 1 alone
    "king_aim_most",  # of the one whose King fell: the units and buildings on him of who had the most, and of the next
    "king_aim_second",
)

_GROWS = {
    "kills": "Kills",
    "razings": "Razings",
    "value_of_kills": "TotalValueOfKills",
    "value_of_razings": "TotalValueOfRazings",
    "hit_points_razed": "HitPointRazings",
    "units_lost": "KilledByOthers",
    "buildings_lost": "RazedByOthers",
    "value_of_units_lost": "ValueKilledByOthers",
    "value_of_buildings_lost": "ValueRazedByOthers",
    "conversions": "Conversions",
    "units_converted_away": "UnitsConverted",
    "food_gathered": "FoodTotal",
    "wood_gathered": "WoodTotal",
    "stone_gathered": "StoneTotal",
    "gold_gathered": "GoldTotal",
    "relic_gold": "RelicIncomeSummation",
    "trade_gold": "TradeIncomeSummation",
    "tribute_sent": "Tribute",
    "tribute_received": "TotalTributeReceived",
    "villagers_created": "VillagersCreatedTotal",
    "villager_idle_seconds": "VillagersIdleSecondsTotal",
    "villager_idle_periods": "VillagersIdlePeriodsTotal",
    "technologies": "ResearchCount",
    "explored": "Exploration",
    "most_relics": "Relics",
    "value_of_units_trained": "UnitsValueTotal",
    "value_of_buildings_built": "BuildingsValueTotal",
    "castles_built": "TotalCastlesBuilt",
    "wonders_built": "TotalWondersBuilt",
    "villagers_lost_to_gaia": "VillagersKilledByGaia",
    "villagers_lost_to_animals": "VillgaersKilledByAnimal",  # so spelt by the game
    "villagers_lost_to_computers": "VillagersKilledByAIPlayer",
    "villagers_lost_to_people": "VillagersKilledByHumanPlayer",
    "gaia_killed": "GaiaKills",
    "most_population": "Population",
    "most_villagers_and_other_civilians": "CivilianPopulation",
    "most_military": "MilitaryPopulation",
}
_OF_THE_MOMENT = {
    "food_left": "Food",
    "wood_left": "Wood",
    "stone_left": "Stone",
    "gold_left": "Gold",
    "population": "Population",
    "civilians": "CivilianPopulation",
    "military": "MilitaryPopulation",
    "age": "CurrentAge",
    "relics": "Relics",
    "castles": "Castle",
    "wonders": "Wonder",
    "value_of_units": "ValueCurrentUnits",
    "value_of_buildings": "ValueCurrentBuildings",
}
_OBJECTS = {
    "villagers": "cVillagerClass",
    "infantry": "cInfantryClass",
    "archers": "cArcherClass",
    "cavalry": "cCavalryClass",
    "siege_weapons": "cSiegeWeaponClass",
    "buildings": "cBuildingClass",
    "kings": _KING,
    "markets": _MARKET,
    "unique_units": _UNIQUE,
}
_PEAKS = ("villagers", "unique_units", "kings", "markets")  # of these the most at once is kept too
_AGES = {"second_of_feudal_age": 1, "second_of_castle_age": 2, "second_of_imperial_age": 3}
# What one player did to each other one, by the number of that one in the battle.
_AGAINST = {"killed": "Kills", "razed": "Razings", "value_killed": "KillValue", "value_razed": "RazingValue"}


@dataclass(frozen=True)
class _Number:
    name: str
    how: str
    of: str


_ALL = (
    *(_Number(name, _MOST, of) for name, of in _GROWS.items()),
    *(_Number(name, _NOW, of) for name, of in _OF_THE_MOMENT.items()),
    *(_Number(name, _COUNT, of) for name, of in _OBJECTS.items()),
    *(_Number(f"most_{name}", _COUNT, _OBJECTS[name]) for name in _PEAKS),
    *(_Number(name, _AGE, str(age)) for name, age in _AGES.items()),
    _Number("second_of_losing_every_king", _LOST, _KING),
    *(_Number(f"{name}_of_player_{n}", _MOST, f"Player{n}{of}") for name, of in _AGAINST.items() for n in range(1, 9)),
    *(_Number(name, _SCRIPT, "") for name in _BY_THE_SCRIPT),
)

NAMES = tuple(each.name for each in _ALL)
COURSE = ("population", "military", "gathered")  # once a minute, in the order of the script
MINUTES = 120  # of the course; a longer battle keeps no more


@cache
def unique_units() -> tuple[int, ...]:
    """Return the numbers of the units that only one civilization has, as the pieces of the civilizations name them."""
    catalogue = load()
    trained = (
        name
        for piece in catalogue.pieces.values()
        if piece.slot == "unit"
        for effect in piece.versions["normal"]
        if effect.do == "train"
        for name in effect.on
    )
    return tuple(sorted({number for name in trained for number in catalogue.things.get(name, ())}))


def _count(of: str) -> list[str]:
    """Give the lines that leave in `found` how many player `p` has."""
    units = unique_units() if of == _UNIQUE else (of,)
    return ["found = 0.0;", *(f"found = found + xsGetObjectCount(p, {each});" for each in units)]


def _lines(place: int, number: _Number) -> list[str]:
    at = f"at + {place}"
    if number.how == _SCRIPT:
        return []
    if number.how == _COUNT:
        if number.name.startswith("most_"):
            return []  # kept by the lines of the count itself
        kept = [f"crucibleNow({at}, found);"]
        if number.name in _PEAKS:
            kept.append(f"crucibleMost(at + {NAMES.index(f'most_{number.name}')}, found);")
        return [*_count(number.of), *kept]
    if number.how == _AGE:
        least = f"{int(number.of) - 1}.5"
        return [f"if (xsPlayerAttribute(p, cAttributeCurrentAge) > {least}) {{", f"    crucibleFirst({at});", "}"]
    if number.how == _LOST:
        had = f"at + {NAMES.index('most_kings')}"
        return [
            *_count(number.of),
            "if (found < 0.5) {",
            f"    if (xsArrayGetFloat(crucibleNumbers, {had}) > 0.5) {{",
            f"        crucibleFirst({at});",
            "    }",
            "}",
        ]
    helper = "crucibleMost" if number.how == _MOST else "crucibleNow"
    return [f"{helper}({at}, xsPlayerAttribute(p, cAttribute{number.of}));"]


def reading() -> str:
    """Return the XS function that reads the numbers of player `p`; `here` says whether those of the moment count."""
    grows = [line for place, each in enumerate(_ALL) if each.how == _MOST for line in _lines(place, each)]
    moment = [line for place, each in enumerate(_ALL) if each.how != _MOST for line in _lines(place, each)]
    return "\n".join(
        (
            "void crucibleCount(int p = 1, bool here = false) {",
            "    int at = (p - 1) * cNumbers;",
            "    float found = 0.0;",
            *(f"    {line}" for line in grows),
            "    if (here) {",
            *(f"        {line}" for line in moment),
            "    }",
            "}",
            "",
        )
    )
