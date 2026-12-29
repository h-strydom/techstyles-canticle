"""Says whether the bench may work with the data that it has."""

from crucible.civs.load import Catalogue


class StaleError(Exception):
    """A match or a part of the data is of another version of the game than the data names."""


def check(catalogue: Catalogue) -> None:
    """Refuse data of the game that was taken from another version.

    Raises:
        StaleError: `lacks.json` is of another game than `game.json` names.
    """
    if catalogue.lacks_game != catalogue.game:
        raise StaleError(
            f"civs/data/lacks.json is from the game {catalogue.lacks_game}, and game.json names {catalogue.game}. "
            + "Take it anew from the data of that game."
        )
