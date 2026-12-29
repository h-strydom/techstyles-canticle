"""Says in words what the data of a game only counts: how much faster, how much sooner, how many more."""

import re
from collections.abc import Callable

from crucible.civs.model import Effect


def value_of(effect: Effect) -> float:
    return 0.0 if effect.value is None else effect.value


def totals(effects: list[Effect], start: float, step: Callable[[float, float], float]) -> list[float]:
    """Each age adds to the ones before."""
    found: list[float] = []
    total = start
    for each in effects:
        total = step(total, value_of(each))
        found.append(total)
    return found


def number(value: float) -> str:
    return f"{round(value, 2):g}"


def pct(factor: float) -> str:
    return f"{round(abs(factor - 1) * 100)}%"


# What shoots from inside its walls. Its projectiles are arrows.
_WALLED = ("Tower", "Towers", "Castle", "Castles", "Town Center", "Krepost", "Donjon")


_SHOTS = re.compile(r"([^;:.]*): (projectiles and projectiles when full|projectiles when full|projectiles) \+(\d+)")


def _shot(found: re.Match[str]) -> str:
    who, what, count = found.groups()
    walled = any(name in who for name in _WALLED)
    one = "arrow" if count == "1" else "arrows"
    more = f"{count} more {one}" if walled else f"{count} more"
    if what == "projectiles when full":
        return f"{who}: shoot up to {more} when full"
    if walled:
        return f"{who}: shoot {more}, also with nobody inside" if "and" in what else f"{who}: always shoot {more}"
    return f"{who}: shoot {more} with each attack"


def shots(text: str) -> str:
    """Say what more projectiles do, where the data only counts them."""
    return _SHOTS.sub(_shot, text)


# Where a work rate is something else than the speed of work. Who is not named here works faster.
_RESEARCH = ("Monaster", "Blacksmith", "University", "Market")


_TRAIN = ("Barracks", "Stable", "Archery Range", "Siege Workshop", "Castle", "Town Center", "Dock", "Harbor", "Krepost")


_GATHER = (
    "Fishing Ship",
    "Fishermen",
    "Farmer",
    "Herder",
    "Shepherd",
    "Hunter",
    "Forager",
    "Miner",
    "Lumberjack",
    "Villager",
)


def _rate(who: str, factors: list[float]) -> tuple[str, str]:
    """Say what a work rate does for those who are named."""
    part = "/".join(str(round(abs(each - 1) * 100)) for each in factors) + "%"
    factor = factors[-1]
    way = "faster" if factor > 1 else "slower"
    if "Trade" in who:
        return "bring", f"{part} {'more' if factor > 1 else 'less'} gold"
    for verb, names in (("research", _RESEARCH), ("train and research", _TRAIN), ("gather", _GATHER)):
        if any(name in who for name in names):
            return verb, f"{part} {way}"
    return "work", f"{part} {way}"


# The blast of these is a hit on several at once. A larger one of a ship or a tower is said as a radius.
_MELEE = ("@scout_line", "@knight_line", "@melee_cavalry", "@infantry", "@cavalry", "@militia_line")


def times_as(count: float) -> str:
    return {2: "twice", 3: "three times"}.get(int(count), f"{number(count)} times")


def in_words(effects: list[Effect], who: str) -> tuple[str, str] | None:
    """Give a change that a number of the data does not tell a reader."""
    first = effects[0]
    one = len(effects) == 1
    if first.stat == "work_rate" and first.do in ("times", "faster"):
        # The ages add up, as they do for every other number.
        return _rate(who, totals(effects, 1, lambda total, value: total * value))
    if first.stat == "reload_time" and first.do == "add" and value_of(first) < 0 and one:
        return "attack", f"{number(-value_of(first))} seconds sooner"
    if first.stat == "blast_width" and first.do == "add" and set(first.on) <= set(_MELEE):
        wide = ", in a wider circle" if value_of(effects[-1]) >= 1 else ""
        return "also hurt", f"enemies beside the target{wide}"
    return None
