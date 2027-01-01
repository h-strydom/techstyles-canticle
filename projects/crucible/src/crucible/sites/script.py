"""The XS that gives the bonus of a site to its holder and takes it from the one before.

The triggers put the holder's number into a variable of the scenario (`triggers.py`), and only this moves bonuses,
once a game second. So what was given is always what is taken. All that the script remembers is in variables of the
scenario, not in its own, so that a loaded game gives nothing twice.
"""

from collections.abc import Sequence

from crucible import variables
from crucible.civs.load import load
from crucible.give.caps import VILLAGERS
from crucible.sites.data import SITES, Gift, Share, Site

PLAYERS = 8
FIRST_VARIABLE = variables.SITES.start  # who holds each site
FIRST_HELD = FIRST_VARIABLE + len(SITES)  # whose bonus of each site the script has given
FIRST_GONE = FIRST_HELD + len(SITES)  # 1 for a player who is no longer in the game
FIRST_GIVEN = FIRST_GONE + PLAYERS  # hit points given to each unit of the ruins that give a part of them


def _lines(gifts: Sequence[Gift], player: str, *, back: bool) -> list[str]:
    return [
        f"xsEffectAmount({g.effect}, {g.target}, {g.what}, {float(g.take if back else g.give):.8f}, {player});"
        for g in gifts
    ]


def _units(share: Share) -> list[int]:
    catalogue = load()
    return sorted({unit for name in catalogue.groups[share.group].things for unit in catalogue.things[name]})


def _shares(share: Share | None, way: str, player: str, first: int) -> list[str]:
    if share is None:
        return []
    return [f"crucible{way}Share({unit}, {first + at}, {player});" for at, unit in enumerate(_units(share))]


def _give(number: int, share: Share) -> str:
    """Return the function that adds a part of a unit's hit points, in the whole numbers that the game holds."""
    return f"""void crucibleGiveShare{number}(int unit = 0, int at = 0, int player = 0) {{
    float part = xsGetObjectAttribute(player, unit, cHitpoints, -1) * {share.part};
    float points = 0.0;
    int whole = 0;
    while (points + 0.5 <= part) {{
        points = points + 1.0;
        whole = whole + 1;
    }}
    xsSetTriggerVariable(at, whole);
    xsEffectAmount(cAddAttribute, unit, cHitpoints, points, player);
}}

"""


TAKE_SHARE = """void crucibleTakeShare(int unit = 0, int at = 0, int player = 0) {
    int whole = xsTriggerVariable(at);
    float points = 0.0;
    while (whole > 0) {
        points = points - 1.0;
        whole = whole - 1;
    }
    xsEffectAmount(cAddAttribute, unit, cHitpoints, points, player);
}

"""


def _cut(number: int, cuts: Sequence[float]) -> str:
    """Return the function that names the factor on the Villagers' food price of each player."""
    lines = [f"    if (player == {n}) {{\n        return ({each:.8f});\n    }}" for n, each in enumerate(cuts, start=1)]
    inside = "\n".join(lines)
    return f"float crucibleCut{number}(int player = 0) {{\n{inside}\n    return (1.0);\n}}\n\n"


def _price(number: int, cuts: Sequence[float]) -> str:
    """Return the functions that lower the price of a Villager, in whole numbers, and give the same number back.

    It is never more than the factor allows: half a food is not taken off.
    """
    return f"""{_cut(number, cuts)}void crucibleGiveCut{number}(int unit = 0, int at = 0, int player = 0) {{
    float part = xsGetObjectAttribute(player, unit, cFoodCost, -1) * (1.0 - crucibleCut{number}(player));
    float points = 0.0;
    int whole = 0;
    while (points + 0.999 <= part) {{
        points = points + 1.0;
        whole = whole + 1;
    }}
    xsSetTriggerVariable(at, whole);
    xsEffectAmount(cAddAttribute, unit, cFoodCost, 0.0 - points, player);
}}

void crucibleTakeCut{number}(int unit = 0, int at = 0, int player = 0) {{
    int whole = xsTriggerVariable(at);
    float points = 0.0;
    while (whole > 0) {{
        points = points + 1.0;
        whole = whole - 1;
    }}
    xsEffectAmount(cAddAttribute, unit, cFoodCost, points, player);
}}

"""


def _moving(site: Site) -> bool:
    """Say whether taking the site moves anything, or it only trickles."""
    return bool(site.gifts) or site.share is not None or bool(site.cut)


def _move(number: int, site: Site, first: int, cuts: Sequence[float]) -> str:
    """Return the function that moves the bonus of one site. `first` is the variable of its first unit."""
    back = [*_lines(site.gifts, "before", back=True), *_shares(site.share, "Take", "before", first)]
    give = _lines(site.gifts, "after", back=False)
    if site.share is not None:
        give += [f"crucibleGiveShare{number}({u}, {first + at}, after);" for at, u in enumerate(_units(site.share))]
    if site.cut:
        back += [f"crucibleTakeCut{number}({u}, {first + at}, before);" for at, u in enumerate(VILLAGERS)]
        give += [f"crucibleGiveCut{number}({u}, {first + at}, after);" for at, u in enumerate(VILLAGERS)]
    blocks = (("before", back), ("after", give))
    # A site that only trickles has nothing to move.
    body: list[str] = []
    for name, moved in blocks:
        if moved:
            body += [f"if ({name} > 0) {{", *(f"    {each}" for each in moved), "}"]
    inside = "\n".join(f"    {each}" for each in body)
    helpers = "" if site.share is None else _give(number, site.share)
    helpers += _price(number, cuts) if site.cut else ""
    return f"{helpers}void crucibleSite{number}(int before = 0, int after = 0) {{\n{inside}\n}}\n"


def _moves(sites: Sequence[Site], players: int, cuts: Sequence[float]) -> str:
    moves, first = [TAKE_SHARE], FIRST_GIVEN
    for number, site in enumerate(sites):
        if not _moving(site):
            continue
        moves.append(_move(number, site, first, cuts or (site.cut,) * players))
        first += 0 if site.share is None else len(_units(site.share))
        first += len(VILLAGERS) if site.cut else 0
    return "".join(moves)


def _trickle(site: Site) -> str:
    if site.trickle is None:
        return ""
    resource, a_minute = site.trickle
    give = f"xsEffectAmount(cModResource, {resource}, cAttributeAdd, {a_minute / 60:.8f}, now);"
    return f"    if (now > 0) {{\n        {give}\n    }}\n"


def _watch(number: int, site: Site) -> str:
    if not _moving(site):
        return f"    now = crucibleHolder({number});\n{_trickle(site)}"
    return f"""    now = crucibleHolder({number});
    was = xsTriggerVariable({FIRST_HELD + number});
    if (now != was) {{
        crucibleSite{number}(was, now);
        xsSetTriggerVariable({FIRST_HELD + number}, now);
    }}
{_trickle(site)}"""


def _gone(player: int) -> str:
    return f"""    if (xsGetPlayerInGame({player}) == false) {{
        xsSetTriggerVariable({FIRST_GONE + player - 1}, 1);
    }}
"""


def script(sites: Sequence[int], players: int, cuts: Sequence[float] = ()) -> str:
    """Return the script for these sites, numbered in the order of the map.

    `cuts` are what each player's Villagers cost in food when he holds that ruin, as a part of what they cost him
    without it. Without them it is the whole of the ruin's for everybody.
    """
    chosen = [SITES[each] for each in sites]
    watches = "".join(_watch(number, site) for number, site in enumerate(chosen))
    gone = "".join(_gone(player) for player in range(1, players + 1))
    return f"""// A holder who is defeated or gone holds nothing.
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

{_moves(chosen, players, cuts)}
rule crucibleSites
    active
    minInterval 1
    maxInterval 1
{{
{gone}    int now = 0;
    int was = 0;
{watches}}}
"""
