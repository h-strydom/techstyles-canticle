"""A borrowed Castle unit stands on a button of the Castle that nothing else uses, as it is and as Elite.

The game was seen to show no button for one that stands where another one is, dark ones too.
"""

import re

import pytest

from crucible.civs.load import load
from crucible.give.commands import UndeliverableError, commands
from crucible.give.script import script
from crucible.give.take import effects_of

# The buttons of the Castle that units, researches and the game itself fill (read from the game's data).
_FILLED = {1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15}
_MOVE = re.compile(r"xsEffectAmount\(cSetAttribute, (\d+), cTrainButton, (\d+)\.0+, 1, (\d+)\);")


def _said(key: str) -> str:
    catalogue = load()
    given = [c for effect in effects_of(catalogue.piece(key), "normal") for c in commands(catalogue, effect)]
    return script({1: given}, {1: (0, 0)})


def _moved(key: str) -> dict[int, tuple[int, int]]:
    """Give each unit that is moved: its button, and which of its places to train it is."""
    return {int(unit): (int(button), int(entry)) for unit, button, entry in _MOVE.findall(_said(key))}


# One of each kind: one place, two kinds of the unit, a second building, a second place that a research opens.
@pytest.mark.parametrize(
    ("key", "forms"),
    [
        ("britons/longbowman", ("Longbowman", "Elite Longbowman")),
        ("bengalis/ratha", ("Ratha (Ranged)", "Ratha (Melee)", "Elite Ratha (Ranged)", "Elite Ratha (Melee)")),
        ("bulgarians/konnik", ("Konnik", "Elite Konnik")),
        ("goths/huskarl", ("Huskarl", "Elite Huskarl")),
        ("huns/tarkan", ("Tarkan", "Elite Tarkan")),
    ],
)
def test_the_unit_and_its_elite_form_go_to_a_free_button_at_their_castle_place(
    key: str, forms: tuple[str, ...]
) -> None:
    things = load().things
    moved = _moved(key)

    assert all(number in moved for name in forms for number in things[name][:1])
    assert not {button for button, _ in moved.values()} & _FILLED
    assert {entry for _, entry in moved.values()} == {0}  # the Castle is the first place of each of them


def test_the_research_of_the_elite_form_is_opened_whatever_it_requires() -> None:
    assert re.search(r"cModifyTech, 365, cAttrSetState, 2\.0+, 1\)", _said("goths/huskarl"))


def test_a_unit_that_no_castle_trains_cannot_be_given() -> None:
    with pytest.raises(UndeliverableError):
        _ = _said("muisca/temple_guard")
