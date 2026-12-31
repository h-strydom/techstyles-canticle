"""What each level of each upgrade opens. This is the only place that says it."""

from collections.abc import Sequence

from crucible.complexity.levels import Levels
from crucible.complexity.stands import Stands

_SHOP = "from the Crown Shop"
EXCHANGE, ANY_AGE = 4, 5  # Levels of Unique Techs.
_MOST_BONUSES = 3
_MOST_TEAM = 2


def swaps(levels: Levels) -> int:
    """Count the own pieces that can give up their place."""
    techs = (0, 1, 1, 2, 2, 2)[levels.unique_techs]
    return 1 + levels.civ_bonuses + techs + min(levels.team_bonus, 1)


def _of(stands: Sequence[Stands], slot: str) -> list[Stands]:
    return [each for each in stands if each.piece.slot == slot]


def _swapped(stands: Sequence[Stands]) -> list[Stands]:
    return [each for each in stands if each.own is not None and each.borrowed]


def _added(stands: Sequence[Stands]) -> list[Stands]:
    return [each for each in stands if each.own is None]


def _needs(name: str, level: int, has: int) -> str:
    return f"Needs {name} level {level}, {_SHOP}" if has < level else ""


def _units(levels: Levels, stands: Sequence[Stands]) -> str:
    units = _of(stands, "unit")
    if len(_swapped(units)) > 1:
        return "Only one unique unit can be swapped"
    added = len(_added(units))
    if added > 1:
        return "Only one unique unit can be added"
    return _needs("Second Guard", added, levels.second_guard)


def _gap(techs: Sequence[Stands]) -> str:
    """Name the unique tech that the data does not have for this civilization, which some of the levels need."""
    owned = [each.own for each in techs if each.own is not None]
    missing = [age for age in ("castle", "imperial") if owned and all(each.age != age for each in owned)]
    if not missing:
        return ""
    return f". The {missing[0].capitalize()} Age tech of the {owned[0].civ} is not in our data yet"


def _ages(levels: Levels, techs: Sequence[Stands]) -> str:
    used = [each.age or each.piece.age for each in techs]
    natural = [each.own.age for each in techs if each.own is not None]
    if used == natural:
        return ""
    needed = EXCHANGE if sorted(used) == sorted(natural) else ANY_AGE
    return _needs("Unique Techs", needed, levels.unique_techs)


def _techs(levels: Levels, stands: Sequence[Stands]) -> str:
    techs = _of(stands, "technology")
    if _added(techs):
        return "A unique tech takes the place of one of your own"
    swapped = _swapped(techs)
    imperial = any(each.own is not None and each.own.age == "imperial" for each in swapped)
    needed = 3 if len(swapped) > 1 else 2 if imperial else len(swapped)
    said = _needs("Unique Techs", needed, levels.unique_techs) or _ages(levels, techs)
    return said + _gap(techs) if said else ""


def _bonuses(levels: Levels, stands: Sequence[Stands]) -> str:
    bonuses = _of(stands, "bonus")
    if _added(bonuses):
        return "A civ bonus takes the place of one of your own"
    needed = len(_swapped(bonuses))
    if needed > _MOST_BONUSES:
        return f"Only {_MOST_BONUSES} civ bonuses can be swapped"
    return _needs("Civ Bonuses", needed, levels.civ_bonuses)


def _team(levels: Levels, stands: Sequence[Stands]) -> str:
    team = _of(stands, "team")
    if len(team) > _MOST_TEAM:
        return "Only two team bonuses"
    borrowed = sum(each.borrowed for each in team)
    needed = 3 if borrowed > 1 else 2 if _added(team) else borrowed
    return _needs("Team Bonus", needed, levels.team_bonus)


def _twice(levels: Levels, stands: Sequence[Stands]) -> str:
    doubled = [each for each in stands if each.twice]
    if not doubled:
        return ""
    if len(doubled) > 1 or doubled[0].piece.slot != "bonus":
        return "Only one civ bonus can count twice"
    return _needs("Twice Blessed", 2 if doubled[0].borrowed else 1, levels.twice_blessed)


def refused(levels: Levels, stands: Sequence[Stands]) -> str:
    """Say why the levels do not open this version of a civilization, or nothing."""
    if len({each.piece.key for each in stands}) < len(stands):
        return "A piece stands only once"
    checks = (_units, _techs, _bonuses, _team, _twice)
    return next((said for check in checks if (said := check(levels, stands))), "")
