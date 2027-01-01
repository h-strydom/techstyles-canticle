"""Says in words what the data of a game only counts: how much faster, how much sooner, how many more."""

from collections.abc import Callable

from crucible.civs.kinds import BUILDERS, REPAIRERS, Targets
from crucible.civs.model import Effect
from crucible.civs.parts import Part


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


def signed(values: list[float], unit: str = "") -> str:
    """Write the values of the ages as "+10/+20%", all with the sign of the first."""
    sign = "+" if values[0] >= 0 else "-"
    return "/".join(f"{sign}{number(abs(each))}" for each in values) + unit


def percent(factors: list[float]) -> str:
    return signed([round((each - 1) * 100) for each in factors], "%")


def pct(factor: float) -> str:
    return f"{round(abs(factor - 1) * 100)}%"


def plural(count: float, one: str) -> str:
    return one if count == 1 else f"{one}s"


# The blast of these is a hit on several at once. A larger one of a ship or a tower is said as a radius.
_MELEE = ("@scout_line", "@knight_line", "@melee_cavalry", "@infantry", "@cavalry", "@militia_line")


def _faster(who: str, targets: Targets, factors: list[float]) -> list[Part]:
    """Say what a work rate does for those who are named."""
    change = percent(factors)
    if targets.healers:
        return [Part(change, "healing speed", who)]
    if targets.traders:
        return [Part(change, "gold", who)]
    if targets.researchers:
        return [Part(change, "research speed", who)]
    if targets.trainers:
        return [Part(change, "training and research speed", who)]
    found: list[Part] = []
    if targets.names - {BUILDERS, REPAIRERS}:
        found.append(Part(change, "gather rate" if targets.gatherers else "work speed", who))
    # A Builder's rate is the time of every building, a Repairer's the speed of repairs.
    if BUILDERS in targets.names:
        found.append(Part(percent([1 / each for each in factors]), "build time", "all buildings"))
    if REPAIRERS in targets.names:
        found.append(Part(change, "repair speed", "Villagers"))
    return found


def _train(who: str, targets: Targets, factor: float) -> Part:
    if targets.buildings:
        return Part(percent([1 / factor]), "build time", who)
    return Part(percent([factor]), "training speed", who)


def _projectiles(effect: Effect, who: str, targets: Targets) -> Part:
    count = number(value_of(effect))
    what = plural(value_of(effect), "arrow" if targets.walled else "projectile")
    if effect.stat == "max_projectiles":
        return Part(f"+{count}", f"{what} when full", who)
    if targets.walled:
        return Part(f"+{count}", what, who, "even with nobody inside")
    return Part(f"+{count}", f"{what} per attack", who)


def _reload(effects: list[Effect], who: str) -> list[Part] | None:
    first = effects[0]
    if first.do == "add" and len(effects) == 1:
        return [Part(signed([value_of(first)]), "seconds between attacks", who)]
    if first.do not in ("times", "faster"):
        return None
    factors = totals(effects, 1, lambda total, value: total * value)
    # "faster" gives the speed, "times" the time between two attacks.
    return [Part(percent(factors if first.do == "faster" else [1 / each for each in factors]), "attack speed", who)]


def in_words(effects: list[Effect], who: str, targets: Targets) -> list[Part] | None:
    """Give a change that a number of the data does not tell a reader."""
    first = effects[0]
    one = len(effects) == 1
    times = first.do in ("times", "faster")
    if first.stat == "work_rate" and times:
        # The ages add up, as they do for every other number.
        return _faster(who, targets, totals(effects, 1, lambda total, value: total * value))
    if first.stat == "reload_time":
        return _reload(effects, who)
    if first.stat == "train_time" and times and one:
        return [_train(who, targets, value_of(first) if first.do == "faster" else 1 / value_of(first))]
    if first.stat in ("projectiles", "max_projectiles") and first.do == "add" and one:
        return [_projectiles(first, who, targets)]
    if first.stat == "blast_width" and first.do == "add" and set(first.on) <= set(_MELEE):
        return [Part("", "wider area damage" if value_of(effects[-1]) >= 1 else "area damage", who)]
    return None
