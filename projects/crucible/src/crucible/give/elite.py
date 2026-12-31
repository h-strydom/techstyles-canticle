"""How a player gets or loses a unit that has an Elite form. What was seen in the game is named as such.

A unit that a civilization does not have by itself is trained at the Castle from the Castle Age, and gets its Elite
form in the Imperial Age. There are two ways to the Elite form, and `WAY` chooses one. A civilization that loses the
unit loses the research with it.

Seen in the game on 2026-12-31: a unit on a button where another one stands, dark ones too, is not shown and cannot
be trained. So a borrowed unit goes to a button that nothing uses, and its Elite form too, as the upgrade to it
brings the button of the Elite form with it. Seen too: the orders of a script work, and a research that is forced
(`cAttrSetState` 2) can be started although what it requires was never researched.

For the Huskarl and the Tarkan (`NOWHERE`) the game's data holds, each, a research without requirements that every
scenario does and that writes "nowhere" into the place where the unit is trained; only the tech tree of its own
civilization leaves it out. So for another civilization the Castle is written back into that first place. Seen in the
game on 2026-12-31 (bench-536482995): both units are then trained at the Castle and become Elite by their research.

Each also has a second kind, for the Barracks or the Stable, which the Goths and the Huns get by a technology of their
own. A borrower is not given it, and a player of those civilizations is given nothing for his own unit. The second
kind is moved along with the first, so whoever can ever give that technology to a borrower has to leave it where it
is, or two units would stand on one button.
"""

from collections.abc import Iterable

from crucible.civs.model import AGES, Elite, Trained
from crucible.give.model import Change, Command

RESEARCH = "research"  # the research of the unit's own civilization is opened, at its usual price
BY_ITSELF = "by itself"  # in the Imperial Age the script does what the research does, at no price
WAY: str = RESEARCH  # The one place to choose.

NOWHERE = frozenset({41, 755})  # the Huskarl and the Tarkan, by their numbers

_CASTLE, _IMPERIAL = AGES.index("castle"), AGES.index("imperial")
# No unit and no research of the game stands on this button of the Castle (read from the data of 101.103.57257).
BUTTON = 9
CASTLE = 82
# No unit and no research stands on this button of the Barracks, the Archery Range, the Stable, the Siege Workshop, the
# Monastery or the Dock (read from the same data). Not yet seen in the game.
SPARE_BUTTON = 10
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


def _moved(elite: Elite) -> list[Change]:
    """Put each form of the unit on the free button, where the Castle trains it."""

    def place_at(unit: int, attribute: str, value: int, place: int | None = None) -> Change:
        return Change(_CASTLE, "cSetAttribute", unit, attribute, value, place=place)

    if not NOWHERE.intersection(elite.units):
        return [place_at(unit, "cTrainButton", BUTTON, place) for unit, place in elite.places]
    return [
        change
        for unit, _ in elite.places
        for change in (
            place_at(unit, "cTrainLocationsEntryMod", 0),  # the first place is the one that is written next
            place_at(unit, "cTrainLocation", CASTLE),
            place_at(unit, "cTrainButton", BUTTON),
        )
    ]


def given(elite: Elite, way: str = "") -> list[Change]:
    """Let a player train the unit and reach its Elite form."""
    trained = _moved(elite) + [Change(_CASTLE, "cEnableObject", unit, "cAttributeEnable", 0) for unit in elite.units]
    return trained + (_done(elite) if (way or WAY) == BY_ITSELF else _opened(elite))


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


def button(at: int) -> int:
    """Give the button of a building that nothing uses."""
    return BUTTON if at == CASTLE else SPARE_BUTTON


def placed(trained: Trained, age: int) -> list[Change]:
    """Put a unit without an Elite form on the free button of the building that trains it."""
    free = button(trained.at)
    return [Change(age, "cSetAttribute", unit, "cTrainButton", free, place=place) for unit, place in trained.places]
