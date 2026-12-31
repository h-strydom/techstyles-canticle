"""Which commands of the game's data each borrowed effect is, and what its card says.

A technology is named by its number in the data. Player numbers that have no name are meant as the data uses them.
The words of a card are ours: the number first, then what it is, then who gets it.
"""

from collections.abc import Callable
from dataclasses import dataclass

from techtree.tree import Command

_FEUDAL, _CASTLE, _IMPERIAL = 1, 2, 3
type Keep = Callable[[Command], bool]


def _all(_: Command) -> bool:
    return True


@dataclass(frozen=True)
class Take:
    """Commands of one technology, or of the team bonus of a civilization, from an age on."""

    source: int | str
    age: int = 0
    keep: Keep = _all


@dataclass(frozen=True)
class Wanted:
    says: tuple[tuple[str, str, str], ...]  # Change, what and who of each part.
    takes: tuple[Take, ...] = ()
    # What the data does with no command of its own: a technology made researchable, a thing switched off.
    adds: tuple[tuple[int, str, int, str, float], ...] = ()


def _attributes(*wanted: int) -> Keep:
    return lambda command: command.c in wanted


def _resources(*wanted: int) -> Keep:
    return lambda command: command.a in wanted


def _opened(age: int, technology: int) -> tuple[int, str, int, str, float]:
    # A technology that is switched on skips what it requires (F-0007), so each waits for the age it asks for.
    return (age, "cModifyTech", technology, "cAttrSetState", 1)


WANTED: dict[str, Wanted] = {
    "no_decay": Wanted((("no", "decay", "meat of hunted animals and Livestock"),), (Take(993),)),
    "thunderclap_bombs": Wanted(
        (("", "explosion on death and extra blasts", "Rocket Carts, Grenadiers and Lou Chuans"),), (Take(997),)
    ),
    "pastures": Wanted(
        (("", "can be built", "Pastures, with their three researches"), ("no", "Farms", "")),
        (Take(1008),),
        (
            (0, "cDisableTech", 216, "0", 0),
            # The researches of the Farm stand on the buttons of the Mill that the Pastures' own take.
            (0, "cDisableTech", 12, "0", 0),
            (0, "cDisableTech", 13, "0", 0),
            (0, "cDisableTech", 14, "0", 0),
            (0, "cEnableObject", 50, "cAttributeDisable", 0),
            _opened(_FEUDAL, 1014),
            _opened(_CASTLE, 1013),
            _opened(_IMPERIAL, 1012),
        ),
    ),
    "lamellar_armor": Wanted(
        (("25%", "of melee damage sent back", "Infantry, Skirmishers and Genitours"),), (Take(1006),)
    ),
    "ordo_cavalry": Wanted((("", "healing while fighting", "Melee Cavalry"),), (Take(1007),)),
    "no_building_requirements": Wanted(
        (("no", "buildings needed for the next Age or other buildings", ""),),
        adds=((0, "xsResearchTechnology", 638, "", 0),),
    ),
    "farm_dropoff": Wanted(
        (("no", "drop-off needed for food", "Farmers"), ("-5%", "work speed", "Farmers")), (Take(654),)
    ),
    "kill_gold": Wanted((("+3", "gold for each military unit defeated", "Mounted Units"),), (Take(62),)),
    "nomads": Wanted(
        (("no", "population room lost with a destroyed House", ""),), (Take(487, _CASTLE), Take(641, _IMPERIAL))
    ),
    "faith_regen": Wanted((("+50%", "faith regain", "Monks"),), (Take(1372),)),
    "fast_research": Wanted((("+25%", "research speed", "all technologies"),), (Take("Portuguese"),)),
    "scorpion_min_range": Wanted((("1", "minimum range", "Scorpions and Heavy Scorpions"),), (Take("Romans"),)),
    "bimaristan": Wanted((("", "healing of several units at once", "Monks"),), (Take(28),)),
    "cheap_foot_soldiers": Wanted(
        (("-5%", "cost per Town Center or Castle, up to -20%", "Infantry and Foot Archers"),), (Take(1469),)
    ),
    "shield_wall": Wanted((("", "armour when massed", "Infantry"),), (Take(1464),)),
    "tech_gold": Wanted(
        (("+20", "gold for each research, not for Age advances", ""),),
        (Take(186), Take(323, _FEUDAL), Take(324, _CASTLE), Take(326, _IMPERIAL)),
    ),
    "high_ground": Wanted((("+25%", "damage from higher ground", "your units"),), (Take(696),)),
    "fallen_refund": Wanted((("15%", "of the cost back", "units that you lose"),), (Take(1396),)),
    "gothikon": Wanted((("", "thrown axes now and then", "Varangian Guards"),), (Take(1474),)),
    # What a piece that we have lacked.
    "map_explored": Wanted((("", "whole map explored", ""),), (Take(1404, keep=_resources(203)),)),
    "charged_blow": Wanted(
        (("", "charged first blow", "Militia-line, Knight-line and Centurions"),),
        (Take(884, keep=_attributes(59, 60, 61, 62)),),
    ),
    "faster_conversion": Wanted(
        (("", "faster conversion", "Monks and Missionaries"),), (Take(492, keep=_resources(176, 177, 180, 181, 182)),)
    ),
    "garrison_arrows": Wanted(
        (("", "arrows from the soldiers inside", "Infantry in Castles"),), (Take(11, keep=_attributes(130)),)
    ),
    "donjon_replaces": Wanted(
        (("no", "Watch Towers, Guard Tower or Keep", ""),),
        adds=(
            (0, "cEnableObject", 79, "cAttributeDisable", 0),
            (0, "cDisableTech", 127, "0", 0),
            (0, "cDisableTech", 140, "0", 0),
            (0, "cDisableTech", 63, "0", 0),
        ),
    ),
    "crusade_limit": Wanted(
        (("5", "Town Centers at most give free Serjeants", ""),), (Take(756, keep=_resources(234)),)
    ),
}
