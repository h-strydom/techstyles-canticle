"""A borrowed Castle unit stands on a button of the Castle that nothing else uses, as it is and as Elite.

The game was seen to show no button for one that stands where another one is, dark ones too.
"""

import re
from typing import cast

import pytest

from crucible.civs.load import load
from crucible.give.buttons import clash
from crucible.give.commands import UndeliverableError, commands
from crucible.give.script import script
from crucible.give.take import effects_of

# The buttons of the Castle that units, researches and the game itself fill (read from the game's data).
_FILLED = {1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15}
_MOVE = re.compile(
    r"xsEffectAmount\(cSetAttribute, (?P<unit>\d+), cTrainButton, (?P<button>\d+)\.0+, 1, (?P<entry>\d+)\);"
)


def _said(key: str, way: str = "") -> str:
    catalogue = load()
    given = [c for effect in effects_of(catalogue.piece(key), "normal") for c in commands(catalogue, effect, way)]
    return script({1: given}, {1: (0, 0)})


def _moved(key: str) -> dict[int, tuple[int, int]]:
    """Give each unit that is moved: its button, and which of its places to train it is."""
    found = _MOVE.finditer(_said(key))
    return {int(move["unit"]): (int(move["button"]), int(move["entry"])) for move in found}


# One of each kind: one place, two kinds of the unit, a second building.
@pytest.mark.parametrize(
    ("key", "forms"),
    [
        ("britons/longbowman", ("Longbowman", "Elite Longbowman")),
        ("bengalis/ratha", ("Ratha (Ranged)", "Ratha (Melee)", "Elite Ratha (Ranged)", "Elite Ratha (Melee)")),
        ("bulgarians/konnik", ("Konnik", "Elite Konnik")),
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


# The data holds a research that every scenario does, and that writes "nowhere" into the place where each of them is
# trained, for every civilization but their own. Writing the Castle back into that place was seen to work (bench).
@pytest.mark.parametrize(("key", "forms"), [("goths/huskarl", (41, 555)), ("huns/tarkan", (755, 757))])
def test_the_units_that_the_data_takes_from_the_castle_get_it_back_as_their_first_place(
    key: str, forms: tuple[int, int]
) -> None:
    said = _said(key)

    for unit in forms:  # the first place is chosen, then written
        chosen = rf"cSetAttribute, {unit}, cTrainLocationsEntryMod, 0\.0+, 1\);\s*"
        written = rf"xsEffectAmount\(cSetAttribute, {unit}, cTrainLocation, 82\.0+, 1\);\s*"
        button = rf"xsEffectAmount\(cSetAttribute, {unit}, cTrainButton, 9\.0+, 1\);"
        assert re.search(chosen + written + button, said)


# The Goths and the Huns have a second kind of each for the Barracks and the Stable, which their own technology brings.
@pytest.mark.parametrize(("key", "castle", "other"), [("goths/huskarl", 41, 759), ("huns/tarkan", 755, 886)])
def test_a_borrower_gets_the_castle_kind_alone(key: str, castle: int, other: int) -> None:
    enabled = {
        int(found) for found in cast("list[str]", re.findall(r"cEnableObject, (\d+), cAttributeEnable", _said(key)))
    }

    assert enabled == {castle}
    assert other not in enabled


def test_the_two_share_the_one_free_button_of_the_castle_with_every_borrowed_unit() -> None:
    catalogue = load()
    brought = [e for key in ("goths/huskarl", "huns/tarkan") for e in effects_of(catalogue.piece(key), "normal")]

    assert clash(catalogue, brought)


def test_the_research_of_the_elite_form_is_opened_whatever_it_requires() -> None:
    assert re.search(r"cModifyTech, 360, cAttrSetState, 2\.0+, 1\)", _said("britons/longbowman"))


def test_a_unit_that_no_castle_trains_cannot_be_given() -> None:
    with pytest.raises(UndeliverableError):
        _ = _said("muisca/temple_guard")
