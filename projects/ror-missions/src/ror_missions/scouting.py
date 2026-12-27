"""Writes the part of a script that sends a scout from one Discovery to the next.

He begins with the nearest one, and waits at each. He knows where they lie, as in the original the file does. What
keeps the search open is his pace, and that stands in opponents.json for each level.
"""

from collections.abc import Sequence

from ror_missions.cursor import UnreadableError
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from ror_missions.our_scripts import Rules
from ror_missions.settings import rome_id

SCOUT, DISCOVERY = "Scout", "Discovery"
TIMER, EVERY = 5, 3  # His orders come every few seconds.
SEEN_FROM = 3  # Tiles from the middle of a Discovery that a trigger sees. Its ruins fill up to 2 of them on a side.


def _far(one: Object, other: Object) -> float:
    return (one.x - other.x) ** 2 + (one.y - other.y) ** 2


def way(original: Original, player: Player) -> list[tuple[int, int]]:
    """Give the tiles of all Discoveries, each one the nearest to the one before.

    Raises:
        UnreadableError: the player has no scout, or more than one.
    """
    scouts = [thing for thing in player.objects if object_name(thing.kind) == SCOUT]
    if len(scouts) != 1:
        raise UnreadableError(f"{player.name} has {len(scouts)} scouts, and the script leads one.")
    here, left = scouts[0], [thing for thing in original.neutral if object_name(thing.kind) == DISCOVERY]
    found: list[tuple[int, int]] = []
    while left:
        here = min(left, key=lambda thing: _far(here, thing))
        left.remove(here)
        found.append((int(here.x), int(here.y)))
    return found


def search(rules: Rules, stops: Sequence[tuple[int, int]]) -> None:
    """Lead the only scout from one place to the next."""
    kind = rome_id(SCOUT)
    for name, value in {
        **{"gl-leg": 38, "gl-leaves": 39, "gl-away": 40},
        **{"gl-scout-x": 85, "gl-scout-y": 86, "gl-stop-x": 87, "gl-stop-y": 88},
    }.items():
        rules.constant(name, value)
    start = ["set-goal gl-leg 1", "up-modify-goal gl-leaves g:= gl-scout-leaves"]
    rules.rule(["true"], [*start, f"enable-timer {TIMER} {EVERY}", "disable-self"])
    now = [f"timer-triggered {TIMER}", "up-compare-goal gl-time g:>= gl-leaves"]
    rules.rule([f"timer-triggered {TIMER}"], ["set-goal gl-away 99"])
    for leg, (x, y) in enumerate(stops, start=1):
        rules.rule(
            [*now, f"goal gl-leg {leg}"],
            [
                *(f"set-goal gl-stop-x {x}", f"set-goal gl-stop-y {y}"),
                *("up-full-reset-search", f"up-find-local c: {kind} c: 1"),
                "up-target-point gl-stop-x action-move -1 -1",
            ],
        )
    rules.rule(
        [*now, f"up-compare-goal gl-leg <= {len(stops)}", "up-set-target-object search-local c: 0"],
        ["up-get-point position-object gl-scout-x", "up-get-point-distance gl-scout-x gl-stop-x gl-away"],
    )
    rules.rule(
        [*now, f"up-compare-goal gl-away <= {SEEN_FROM}"],
        [
            "up-modify-goal gl-leg c:+ 1",
            *("up-modify-goal gl-leaves g:= gl-time", "up-modify-goal gl-leaves g:+ gl-scout-waits"),
        ],
    )
    rules.rule([f"timer-triggered {TIMER}"], [f"disable-timer {TIMER}", f"enable-timer {TIMER} {EVERY}"])
