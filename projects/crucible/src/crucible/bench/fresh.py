"""Says whether the bench may work with the data that it has."""

from crucible.civs.load import Catalogue


class StaleError(Exception):
    """A match or a part of the data is of another version of the game than the data names."""


def check(catalogue: Catalogue) -> None:
    """Refuse data of the game that was taken from another version.

    Raises:
        StaleError: `lacks.json`, `elites.json` or `trained.json` is of another game than `game.json` names.
    """
    for name, game in (
        ("lacks.json", catalogue.lacks_game),
        ("elites.json", catalogue.elites_game),
        ("trained.json", catalogue.trained_game),
    ):
        if game != catalogue.game:
            raise StaleError(
                f"civs/data/{name} is from the game {game}, and game.json names {catalogue.game}. "
                + "Take it anew from the data of that game."
            )
