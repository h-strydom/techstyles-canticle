"""The report of the battle that is out, read before anything says how it stands, ends it or replaces it.

The Grand Melee and a run of the Crucible both ask here, so neither can lose a result that the game already has.
"""

from collections.abc import Callable

from crucible.screen import result
from crucible.screen.values import Match
from crucible.session import Session, View


def report_first(
    session: Session, mark: int, difficulty: str, settle: Callable[[View], Match]
) -> tuple[Match, View | None]:
    """Read what the game says of the battle with this mark, and pay an end of it.

    Give how the battle stands, and what was said at an end without a winner, which the player has to decide on.
    """
    session.watch(mark)  # after a new start of the app
    view = session.view()
    if view.outcome in ("won", "lost"):
        return settle(view), None
    left = view if view.outcome in ("no winner", "ally plays on") else None
    return result.unfinished(view, difficulty), left
