"""The XS that gives the bonus of a site to its holder and takes it from the one before.

The triggers put the holder's number into a variable of the scenario (`triggers.py`), and only this moves bonuses,
once a game second. So what was given is always what is taken.
"""

from collections.abc import Sequence

from crucible.civs.load import load
from crucible.sites.data import SITES, Gift, Share, Site

FIRST_VARIABLE = 8  # of the sites; 0 to 7 hold the defeats


def _lines(gifts: Sequence[Gift], player: str, *, back: bool) -> list[str]:
    return [
        f"xsEffectAmount({g.effect}, {g.target}, {g.what}, {float(g.take if back else g.give):.8f}, {player});"
        for g in gifts
    ]


def _units(share: Share) -> list[int]:
    catalogue = load()
    return sorted({unit for name in catalogue.groups[share.group].things for unit in catalogue.things[name]})


def _shares(number: int, share: Share | None, way: str, player: str) -> list[str]:
    if share is None:
        return []
    return [f"crucible{way}Share{number}({unit}, {at}, {player});" for at, unit in enumerate(_units(share))]


def _helpers(number: int, share: Share) -> str:
    """Return the two functions that add a part of a unit's hit points and take the same number back."""
    return f"""int crucibleGiven{number} = -1;

void crucibleGiveShare{number}(int unit = 0, int at = 0, int player = 0) {{
    float points = xsGetObjectAttribute(player, unit, cHitpoints, -1) * {share.part};
    xsArraySetFloat(crucibleGiven{number}, at, points);
    xsEffectAmount(cAddAttribute, unit, cHitpoints, points, player);
}}

void crucibleTakeShare{number}(int unit = 0, int at = 0, int player = 0) {{
    float points = 0.0 - xsArrayGetFloat(crucibleGiven{number}, at);
    xsEffectAmount(cAddAttribute, unit, cHitpoints, points, player);
}}

"""


def _cut(number: int, cuts: Sequence[float]) -> str:
    """Return the function that names the factor on the Villagers' food price of each player."""
    lines = [f"    if (player == {n}) {{\n        return ({each:.8f});\n    }}" for n, each in enumerate(cuts, start=1)]
    inside = "\n".join(lines)
    return f"float crucibleCut{number}(int player = 0) {{\n{inside}\n    return (1.0);\n}}\n\n"


def _price(number: int, site: Site, player: str, *, back: bool) -> list[str]:
    if not site.cut:
        return []
    factor = f"crucibleCut{number}({player})"
    value = f"1.0 / {factor}" if back else factor
    return [f"xsEffectAmount(cMulAttribute, cVillagerClass, cFoodCost, {value}, {player});"]


def _move(number: int, site: Site, cuts: Sequence[float]) -> str:
    back = [*_lines(site.gifts, "before", back=True), *_shares(number, site.share, "Take", "before")]
    back += _price(number, site, "before", back=True)
    give = [*_lines(site.gifts, "after", back=False), *_shares(number, site.share, "Give", "after")]
    give += _price(number, site, "after", back=False)
    body = ["if (before > 0) {", *(f"    {each}" for each in back), "}"]
    body += ["if (after > 0) {", *(f"    {each}" for each in give), "}"]
    inside = "\n".join(f"    {each}" for each in body)
    helpers = "" if site.share is None else _helpers(number, site.share)
    helpers += _cut(number, cuts) if site.cut else ""
    return f"{helpers}void crucibleSite{number}(int before = 0, int after = 0) {{\n{inside}\n}}\n"


def _arrays(sites: Sequence[Site]) -> str:
    found = {number: len(_units(site.share)) for number, site in enumerate(sites) if site.share}
    return "".join(
        f'        crucibleGiven{number} = xsArrayCreateFloat({count}, 0.0, "crucibleGiven{number}");\n'
        for number, count in found.items()
    )


def _trickle(site: Site) -> str:
    if site.trickle is None:
        return ""
    resource, a_minute = site.trickle
    give = f"xsEffectAmount(cModResource, {resource}, cAttributeAdd, {a_minute / 60:.8f}, now);"
    return f"    if (now > 0) {{\n        {give}\n    }}\n"


def _watch(number: int, site: Site) -> str:
    return f"""    now = crucibleHolder({number});
    was = xsArrayGetInt(crucibleHeld, {number});
    if (now != was) {{
        crucibleSite{number}(was, now);
        xsArraySetInt(crucibleHeld, {number}, now);
    }}
{_trickle(site)}"""


def script(sites: Sequence[int], players: int, cuts: Sequence[float] = ()) -> str:
    """Return the script for these sites, numbered in the order of the map.

    `cuts` are what each player's Villagers cost in food when he holds that ruin, as a part of what they cost him
    without it. Without them it is the whole of the ruin's for everybody.
    """
    chosen = [SITES[each] for each in sites]
    moves = "".join(_move(number, site, cuts or (site.cut,) * players) for number, site in enumerate(chosen))
    watches = "".join(_watch(number, site) for number, site in enumerate(chosen))
    return f"""int crucibleHeld = -1;

// A holder who is defeated or gone holds nothing.
int crucibleHolder(int site = 0) {{
    int p = xsTriggerVariable({FIRST_VARIABLE} + site);
    if ((p < 1) || (p > {players})) {{
        return (0);
    }}
    if ((xsTriggerVariable(p - 1) > 0) || (xsGetPlayerInGame(p) == false)) {{
        return (0);
    }}
    return (p);
}}

{moves}
rule crucibleSites
    active
    minInterval 1
    maxInterval 1
{{
    if (crucibleHeld < 0) {{
        crucibleHeld = xsArrayCreateInt({len(chosen)}, 0, "crucibleHeld");
{_arrays(chosen)}    }}
    int now = 0;
    int was = 0;
{watches}}}
"""
