"""Names what is given for a version, so that a proof does not outlive a change of it."""

import hashlib
import json
from dataclasses import dataclass

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.give.commands import commands, numbers_of, technologies_of
from crucible.give.script import script


@dataclass(frozen=True)
class Sent:
    """Two digests: of the script for one player, and of the numbers that the targets stand for."""

    delivered: str
    targets: str


def _short(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def sent(catalogue: Catalogue, effects: tuple[Effect, ...], way: str = "") -> Sent:
    """Give the digests of a version. The player and his place on the map do not count.

    `way` is how an Elite form comes, if not as `elite.WAY` says.

    Raises:
        UndeliverableError: nothing gives one of the effects.
    """
    given = [command for effect in effects for command in commands(catalogue, effect, way)]
    targets = [(numbers_of(catalogue, each), technologies_of(catalogue, each)) for each in effects]
    return Sent(_short(script({0: given}, {0: (0, 0)})), _short(json.dumps(targets)))
