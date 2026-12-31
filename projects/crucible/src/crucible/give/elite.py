"""How a player gets or loses a unit that has an Elite form. What was seen in the game is named as such.

A unit that a civilization does not have by itself is trained at the Castle from the Castle Age, and gets its Elite
form in the Imperial Age. There are two ways to the Elite form, and `WAY` chooses one. A civilization that loses the
unit loses the research with it.

Seen in the game on 2026-12-31: a unit on a button where another one stands, dark ones too, is not shown and cannot
be trained. So a borrowed unit goes to a button that nothing uses, and its Elite form too, as the upgrade to it
brings the button of the Elite form with it. Seen too: the orders of a script work, and a research that is forced
(`cAttrSetState` 2) can be started although what it requires was never researched.
"""

from collections.abc import Iterable

from crucible.civs.model import AGES, Elite
from crucible.give.model import Change

RESEARCH = "research"  # the research of the unit's own civilization is opened, at its usual price
BY_ITSELF = "by itself"  # in the Imperial Age the script does what the research does, at no price
WAY = RESEARCH  # The one place to choose.

_CASTLE, _IMPERIAL = AGES.index("castle"), AGES.index("imperial")
# No unit and no research of the game stands on this button of the Castle (read from the data of 101.103.57257).
BUTTON = 9
CASTLE = 82
# The effects of the game's data that a research of an Elite form holds, by their number.
_EFFECTS = {0: "cSetAttribute", 3: "cUpgradeUnit", 4: "cAddAttribute", 5: "cMulAttribute"}


def _opened(elite: Elite) -> list[Change]:
    """Open the research, whatever it requires: its own civilization's unit, which this player does not have.

    Only in the Imperial Age, as nothing else holds it back then.
    """
    return [Change(_IMPERIAL, "cModifyTech", elite.research, "cAttrSetState", 2)]  # 2 is cAttributeForce


def _done(elite: Elite) -> list[Change]:
    """Do what the research does: the upgrade reaches the units that stand and those that are made later."""
    return [
        # An upgrade names the new unit where the others name the attribute.
        Change(_IMPERIAL, _EFFECTS[kind], unit, str(second if _EFFECTS[kind] == "cUpgradeUnit" else attribute), value)
        for kind, unit, second, attribute, value in elite.does
    ]


def given(elite: Elite, way: str = "") -> list[Change]:
    """Let a player train the unit and reach its Elite form."""
    moved = [Change(_CASTLE, "cSetAttribute", unit, "cTrainButton", BUTTON, place) for unit, place in elite.places]
    trained = moved + [Change(_CASTLE, "cEnableObject", unit, "cAttributeEnable", 0) for unit in elite.units]
    return trained + (_opened(elite) if (way or WAY) == RESEARCH else _done(elite))


def taken(elite: Elite, forms: Iterable[int]) -> list[Change]:
    """Take the unit and its Elite research from the civilization that has them.

    What switches the unit on in the Castle Age is switched off before it happens, and the unit once more then.
    """
    techs = [Change(0, "cDisableTech", each, "0", 0) for each in (*elite.made_by, elite.research)]
    units = sorted({*forms, *(unit for kind, unit, *_ in elite.does if _EFFECTS[kind] == "cUpgradeUnit")})
    return techs + [
        Change(age, "cEnableObject", unit, "cAttributeDisable", 0) for age in (0, _CASTLE) for unit in units
    ]
