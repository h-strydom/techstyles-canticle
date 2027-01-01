"""Saves with battles of the past, for the tests of feats and achievements."""

from collections.abc import Mapping

from melee_battles import battle

from crucible.melee.fought import Fought, Taken
from crucible.melee.model import Rolled
from crucible.melee.save import Save
from crucible.report import Tally


def fought(  # noqa: PLR0913 what a test says about a battle, each named
    numbers: Mapping[str, int] | None = None,
    *,
    won: bool = True,
    civ: str = "Goths",
    rolled: Rolled | None = None,
    defeated: tuple[bool, ...] = (True,),
    length: int | None = None,
) -> Fought:
    players = () if numbers is None else (Tally(numbers),)
    return Fought(
        rolled or battle(),
        Taken(civ),
        won,
        defeated=defeated,
        length=length,
        players=players,
        report=7 if players else 0,
    )


def save_of(*battles: Fought) -> Save:
    return Save(battles=battles)
