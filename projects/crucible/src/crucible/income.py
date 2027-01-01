"""What upgrades of the Glory Store pay the player during a battle: Tithes by the minute, Plunder by the kill.

The method is that of the old Crucible, where both were played. Each payment is a whole number, as a share of one got
lost there when XS multiplied a whole number with a fraction.
"""

from collections.abc import Mapping

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.battle import Battle
from crucible.civs.load import shipped
from crucible.field import YOU
from crucible.give.commands import INCOME
from scenarios.library import Scenario

CENTERS, CASTLES = 6, 4  # of each, the most that pay
_FOOD, _WOOD, _STONE, _GOLD = range(4)  # the game's numbers

_PAY = f"""void cruciblePay(int resource = 0, int amount = 0) {{
    if (amount > 0) {{
        float whole = 0.0;
        whole = whole + amount;
        xsEffectAmount(cModResource, resource, cAttributeAdd, whole, {YOU});
    }}
}}
"""


def _standing(name: str) -> str:
    """Count what stands of a building, in each of its forms."""
    return " + ".join(f"xsGetObjectCount({YOU}, {number})" for number in shipped().things[name])


def _tithes(each: Mapping[str, int]) -> str:
    """Pay once a minute. `parish` pays what `tithe` does not: for a Castle food and wood, and so on."""
    pays = (
        *((resource, "centers", each["tithe"]) for resource in (_FOOD, _WOOD)),
        *((resource, "castles", each["tithe"]) for resource in (_GOLD, _STONE)),
        *((resource, "castles", each["parish"]) for resource in (_FOOD, _WOOD)),
        *((resource, "centers", each["parish"]) for resource in (_GOLD, _STONE)),
    )
    lines = "\n".join(f"    cruciblePay({resource}, {of} * {amount});" for resource, of, amount in pays if amount)
    return f"""int crucibleTithesDue = 60;

rule crucibleTithes
    active
    minInterval 1
{{
    if (xsGetGameTime() < crucibleTithesDue) {{
        return;
    }}
    crucibleTithesDue = crucibleTithesDue + 60;
    int centers = {_standing("Town Center")};
    if (centers > {CENTERS}) {{
        centers = {CENTERS};
    }}
    int castles = xsGetObjectCount({YOU}, {BuildingInfo.CASTLE.ID});
    if (castles > {CASTLES}) {{
        castles = {CASTLES};
    }}
{lines}
}}
"""


def _plunder(tens: int, razed: int) -> str:
    """Pay gold for every ten kills, and for every building razed."""
    return f"""int cruciblePlunderedTens = 0;
int cruciblePlunderedRazings = 0;

rule cruciblePlunder
    active
    minInterval 1
{{
    int kills = xsPlayerAttribute({YOU}, cAttributeKills);
    int razings = xsPlayerAttribute({YOU}, cAttributeRazings);
    int tens = kills / 10;
    if (tens > cruciblePlunderedTens) {{
        cruciblePay({_GOLD}, (tens - cruciblePlunderedTens) * {tens});
        cruciblePlunderedTens = tens;
    }}
    if (razings > cruciblePlunderedRazings) {{
        cruciblePay({_GOLD}, (razings - cruciblePlunderedRazings) * {razed});
        cruciblePlunderedRazings = razings;
    }}
}}
"""


def script(each: Mapping[str, int]) -> str:
    """Give the XS for these amounts, by what pays them, or nothing."""
    if not any(each.values()):
        return ""
    parts = [_PAY]
    if each["tithe"] or each["parish"]:
        parts.append(_tithes(each))
    if each["plunder"] or each["sack"]:
        parts.append(_plunder(each["plunder"], each["sack"]))
    return "\n".join(parts)


def add(scenario: Scenario, battle: Battle) -> None:
    """Add what pays the player, in a battle that gives it."""
    effects = battle.players[0].effects
    found = script({name: int(sum(each.value or 0 for each in effects if each.do == name)) for name in INCOME})
    if found:
        scenario.xs_manager.add_script(xs_string=found)
