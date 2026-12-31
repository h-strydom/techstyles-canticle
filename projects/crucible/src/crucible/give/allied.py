"""Names what an ally gets of a version, so that a yes for it does not outlive a change of it."""

import hashlib

from crucible.civs.load import Catalogue
from crucible.civs.model import Effect
from crucible.give.commands import commands
from crucible.give.script import script
from crucible.give.team import shared

_OWNER, _ALLY = 1, 2


def given_to_allies(catalogue: Catalogue, effects: tuple[Effect, ...]) -> str:
    """Give the digest of the script that an ally of the one who has these effects gets, or nothing.

    Raises:
        UndeliverableError: nothing gives one of the effects.
    """
    given = [command for effect in effects for command in commands(catalogue, effect)]
    found = shared({_OWNER: given}, (1, 1)).get(_ALLY)
    if not found:
        return ""
    return hashlib.sha256(script({_ALLY: found}, {_ALLY: (0, 0)}).encode()).hexdigest()[:16]
