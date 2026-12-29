"""Says whether an opponent with a town can pay for his attacks, and settles it where he cannot.

Attacks that come more often must not become smaller (#4285, and the owner of Colonization of Ionia: "Attacks are
small"). The sum, for each level: what the largest wave and the voyages ask in a minute, ships and transports too, all
of them lost, against what his villagers bring. With the sheet's pause he pays for some part of that size, often for
all of it. With the shorter pause he must pay for as much. Where he does not, the size comes first: more villagers, up
to half as many again, and only then a longer pause, never longer than the sheet's. A gift of stock would only move the
day on which it runs out, so none is given.

The incomes are our assumption, and nobody has measured them. Stocks and what the map holds are not counted.
"""

import math

from ror_missions.army_defaults import with_army, with_steps
from ror_missions.originals import Player
from ror_missions.settings import MINUTE, SHARES, SOONER, Paid, Settings, numbers, presses
from ror_missions.trickle import NO_WARSHIPS, SHIPS, of_one

RESOURCES = ("food", "wood", "stone", "gold")  # As a price names them.
A_MINUTE = (19, 18, 18, 18)  # What one villager brings of each.
TOLERANCE = 0.01
MORE = 1.5  # At most so often the villagers of the sheet,
MOST = 40  # and never more than these.
STEP = 0.1  # In such steps the pause grows.
TRANSPORT_WOOD = 150
A_BUILDING = 100  # What one building that trains asks in a minute: a soldier of 60 about every 36 seconds.


def _shares(settings: Settings) -> list[int]:
    """Give the percent of his villagers for each resource, as the last step of his army sets them."""
    food, wood, gold, stone = (*settings.get("town", {}).get("gather", [100]), 0, 0, 0)[:4]
    for step in settings.get("army", []):
        if "gather" in step:
            food, wood, gold, stone = (*step["gather"], 0, 0, 0)[:4]
    return [food, wood, stone, gold]


def leaving(settings: Settings) -> tuple[list[str], list[str]]:
    """Name the kinds that leave in waves, and those that go aboard a transport."""
    trains = settings.get("trains", {})
    ships = [name for name in trains if name in SHIPS]
    soldiers = [name for name in trains if name not in SHIPS | NO_WARSHIPS]
    return (ships if settings.get("attack", {}).get("how") == "ships" else soldiers), soldiers


def _price(player: Player, settings: Settings, names: list[str]) -> list[float]:
    trains = {name: max(settings.get("trains", {})[name], 1) for name in names}
    return of_one(player, trains, names)


def demand(player: Player, settings: Settings, level: str) -> list[float]:
    """Give what his largest waves and his voyages ask in a minute, all of them lost, for each resource."""
    values, attack = numbers(level, settings), settings.get("attack", {})
    leave, soldiers = leaving(settings)
    found = [0.0] * len(RESOURCES)
    if attack and "follows" not in attack and leave and values["gl-pause"]:
        for place, each in enumerate(_price(player, settings, leave)):
            found[place] += values["gl-largest"] * each * MINUTE / values["gl-pause"]
    if "landing" in settings and soldiers:
        voyage = [values["gl-landing-holds"] * each for each in _price(player, settings, soldiers)]
        voyage[RESOURCES.index("wood")] += TRANSPORT_WOOD
        for place, each in enumerate(voyage):
            found[place] += each * MINUTE / values["gl-landing-rests"]
    return found


def income(settings: Settings, level: str) -> list[float]:
    """Give what his villagers bring in a minute, for each resource."""
    villagers = numbers(level, settings)["gl-villagers-wanted"]
    return [villagers * share / 100 * A_MINUTE[place] for place, share in enumerate(_shares(settings))]


def paid_for(player: Player, settings: Settings, level: str) -> list[float]:
    """Give for each resource which part of the wanted size his villagers pay for between two attacks, 1 at the most.

    Of what none of his villagers gathers nothing can be said, so it counts as paid: its kinds drop out when the stock
    is spent, and the others fill the waves.
    """
    asked, brought = demand(player, settings, level), income(settings, level)
    return [min(1.0, got / each) if got and each else 1.0 for got, each in zip(brought, asked, strict=True)]


def _sheet(settings: Settings) -> Settings:
    """Return his settings with the pauses of the sheet, before any of them was shortened."""
    changed = settings.copy()
    changed["paid"] = {level: {"stretch": 1 / SOONER[level]} for level in SHARES}
    return changed


def short(player: Player, settings: Settings, level: str) -> list[str]:
    """Name what pays for less of each attack than it did with the sheet's pause and villagers."""
    before = paid_for(player, _sheet(settings), level)
    now = paid_for(player, settings, level)
    return [name for name, was, part in zip(RESOURCES, before, now, strict=True) if part < was - TOLERANCE]


def _with(settings: Settings, level: str, paid: Paid) -> Settings:
    changed = settings.copy()
    changed["paid"] = {**settings.get("paid", {}), level: paid}
    return changed


def _settled(player: Player, settings: Settings, level: str) -> Settings:
    """Give him on a level what he needs: more villagers, and where they are not enough a longer pause."""
    if not short(player, settings, level):
        return settings
    sheet = numbers(level, settings)["gl-villagers-wanted"]
    most = max(sheet, min(math.ceil(sheet * MORE), MOST))
    # The sum of the sheet is taken with its own villagers, so it is kept aside while they grow.
    asked = paid_for(player, _sheet(settings), level)
    for villagers in range(sheet + 1, most + 1):
        settings = _with(settings, level, {"villagers": villagers})
        if _reaches(player, settings, level, asked):
            return settings
    stretch = 1.0
    while stretch < 1 / SOONER[level] and not _reaches(player, settings, level, asked):
        stretch += STEP
        settings = _with(settings, level, {"villagers": most, "stretch": round(stretch, 1)})
    return settings


def _reaches(player: Player, settings: Settings, level: str, asked: list[float]) -> bool:
    now = paid_for(player, settings, level)
    return all(part >= was - TOLERANCE for part, was in zip(now, asked, strict=True))


def _affords(settings: Settings, level: str) -> int:
    """Give how many buildings that train his villagers can feed at once."""
    villagers = numbers(level, settings)["gl-villagers-wanted"]
    brought = sum(villagers * share / 100 * A_MINUTE[place] for place, share in enumerate(_shares(settings)))
    return max(2, int(brought // A_BUILDING))


def gold_of_a_wave(player: Player, settings: Settings) -> int:
    """Give the gold that one of his largest waves costs on Hard, and 0 for who does not press."""
    leave, _ = leaving(settings)
    if not presses(settings) or not leave:
        return 0
    gold = _price(player, settings, leave)[RESOURCES.index("gold")]
    return max(1, round(numbers("hard", settings)["gl-largest"] * gold))


def _bare(player: Player, settings: Settings) -> Settings:
    """Settle him without those who shoot, whom every wave has since 2026-12-29."""
    found = with_steps(settings, player)
    for level in SHARES:
        found = _settled(player, found, level)
    return found


def _no_less(settings: Settings, bare: Settings) -> Settings:
    """Give him on no level fewer villagers or a shorter pause than without those who shoot.

    They cost no gold, so by the sum he would need fewer villagers, in missions that were played and found right.
    """
    for level in SHARES:
        villagers = max(numbers(level, each)["gl-villagers-wanted"] for each in (settings, bare))
        stretch = max(each.get("paid", {}).get(level, {}).get("stretch", 1.0) for each in (settings, bare))
        if villagers == numbers(level, settings)["gl-villagers-wanted"] and stretch == 1.0:
            continue
        paid: Paid = {"villagers": villagers}
        if stretch > 1:
            paid["stretch"] = stretch
        settings = _with(settings, level, paid)
    return settings


def settle(player: Player, settings: Settings) -> Settings:
    """Return his settings with what each level needs so that he can pay.

    Only whose attacks press is changed. Everybody else keeps what the sheet says.
    """
    attack = settings.get("attack", {})
    if not presses(settings) or not (attack or "landing" in settings):
        return settings
    ready = with_army(settings, player)
    found = ready
    for level in SHARES:
        found = _settled(player, found, level)
    found = _no_less(found, _bare(player, settings))
    paid = dict(found.get("paid", {}))
    paid["hard"] = {**paid.get("hard", {}), "makers": _affords(found, "hard")}
    changed = settings.copy()
    changed["paid"] = paid
    return changed
