"""How a player gets or loses a unit that has an Elite form. None of it was yet seen in the game.

A unit that a civilization does not have by itself is trained from the Castle Age, where the game trains it, and gets
its Elite form in the Imperial Age. There are two ways to the Elite form, and `WAY` chooses one. A civilization that
loses the unit loses the research with it.
"""

from collections.abc import Iterable

from crucible.civs.model import AGES, Elite
from crucible.give.model import Change, Command

RESEARCH = "research"  # the research of the unit's own civilization is opened, at its usual price
BY_ITSELF = "by itself"  # in the Imperial Age the script does what the research does, at no price
WAY: str = RESEARCH  # The one place to choose.

_CASTLE, _IMPERIAL = AGES.index("castle"), AGES.index("imperial")
# The effects of the game's data that a research of an Elite form holds, by their number.
_EFFECTS = {0: "cSetAttribute", 3: "cUpgradeUnit", 4: "cAddAttribute", 5: "cMulAttribute"}


def _opened(elite: Elite) -> list[Change]:
    """Open the research. Only in the Imperial Age: a technology that is switched on skips what it requires (F-0007)."""
    return [Change(_IMPERIAL, "cModifyTech", elite.research, "cAttrSetState", 1)]  # 1 is cAttributeEnable


def _done(elite: Elite) -> list[Change]:
    """Do what the research does: the upgrade reaches the units that stand and those that are made later."""
    return [
        # An upgrade names the new unit where the others name the attribute.
        Change(_IMPERIAL, _EFFECTS[kind], unit, str(second if _EFFECTS[kind] == "cUpgradeUnit" else attribute), value)
        for kind, unit, second, attribute, value in elite.does
    ]


def given(elite: Elite, way: str = "") -> list[Change]:
    """Let a player train the unit and reach its Elite form."""
    trained = [Change(_CASTLE, "cEnableObject", unit, "cAttributeEnable", 0) for unit in elite.units]
    return trained + (_opened(elite) if (way or WAY) == RESEARCH else _done(elite))


def never(commands: Iterable[Command], elite: Elite) -> list[Command]:
    """Give the commands without those that lead to the Elite form, for who is to do without it."""
    dropped: set[Command] = {*_opened(elite), *_done(elite)}
    return [each for each in commands if each not in dropped]


def taken(elite: Elite, forms: Iterable[int]) -> list[Change]:
    """Take the unit and its Elite research from the civilization that has them.

    What switches the unit on in the Castle Age is switched off before it happens, and the unit once more then.
    """
    techs = [Change(0, "cDisableTech", each, "0", 0) for each in (*elite.made_by, elite.research)]
    units = sorted({*forms, *(unit for kind, unit, *_ in elite.does if _EFFECTS[kind] == "cUpgradeUnit")})
    return techs + [
        Change(age, "cEnableObject", unit, "cAttributeDisable", 0) for age in (0, _CASTLE) for unit in units
    ]
