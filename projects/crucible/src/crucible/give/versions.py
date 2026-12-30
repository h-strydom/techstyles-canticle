"""The commands of whole versions of pieces, as a battle and the bench give them."""

from collections.abc import Iterable

from crucible.civs.load import Catalogue
from crucible.give.commands import commands
from crucible.give.model import Command
from crucible.give.take import effects_of


def of_versions(catalogue: Catalogue, chosen: Iterable[tuple[str, str]], way: str = "") -> list[Command]:
    """Give the commands of several versions of pieces, each named by its key and version.

    `way` is how an Elite form comes, if not as `elite.WAY` says.

    Raises:
        UndeliverableError: nothing gives one of their effects yet.
    """
    return [
        command
        for key, version in chosen
        for effect in effects_of(catalogue.piece(key), version)
        for command in commands(catalogue, effect, way)
    ]
