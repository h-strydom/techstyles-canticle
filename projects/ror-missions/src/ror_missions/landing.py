"""Writes the part of a script that lands soldiers from a transport, again and again.

Every opponent with `landing` in his settings has it. The game has not yet shown all of it (tries.md, "Landing").
"""

from dataclasses import dataclass

from ror_missions.our_scripts import Rules, in_numbers, script
from ror_missions.shores import ASHORE

type Tile = tuple[int, int]


@dataclass(frozen=True)
class Landing:
    """How somebody lands. All times are in seconds, and all distances in tiles."""

    beach: Tile
    goal: Tile  # Where those who are ashore fight their way to.
    first: int
    pause: int
    size: int = 5  # A Light Transport of Return of Rome holds no more.
    siege: int = 0  # So many of them are siege weapons.
    boards: int = 40  # So long they may take to go aboard,
    sails: int = 120  # and so long the ship to sail and to unload.
    near: int = 30  # Only those who are so near to the ship go aboard.
    inland: int = ASHORE  # Whoever is so near to the beach is ashore.
    spare: Tile | None = None  # Where it goes when the person has built on the beach.
    guards: int = 0  # So many never board: those nearest to what they guard.
    post: Tile | None = None  # What they guard. Without it, their home.
    escort: bool = False  # The warships go with the ship.
    harbour: Tile | None = None  # Water where the ship waits for its passengers, when not where it is built.
    counted: bool = False  # Whether it sails only so often as `gl-landing-times` says.
    waits: tuple[int, ...] = ()  # The numbers of the triggers that must all have come before the first landing.


def by_level() -> str:
    """Return the rule of a mission: its times and its size are those of the level, which goals hold."""
    rules = Rules()
    rules.rule(
        ["true"],
        [
            "up-modify-goal gl-landing-at g:= gl-landing-starts",
            "up-modify-goal gl-landing-pause g:= gl-landing-rests",
            "up-modify-goal gl-landing-size g:= gl-landing-holds",
            "disable-self",
        ],
    )
    return in_numbers("\n".join(rules.lines))


def by_sea(plan: Landing) -> str:
    """Return the part of the script. It stands behind the first part, which counts the time."""
    rules = Rules()
    for name, value in {
        **{"landing-first": plan.first, "landing-pause": plan.pause, "landing-size": plan.size},
        **{"landing-siege": plan.siege, "landing-boards": plan.boards, "landing-sails": plan.sails},
        **{"landing-near": plan.near, "landing-inland": plan.inland},
        **{"gl-beach-x": 105, "gl-beach-y": 106, "gl-inland-x": 109, "gl-inland-y": 110},
    }.items():
        rules.constant(name, value)
    places = dict(
        zip(("gl-beach-x", "gl-beach-y", "gl-inland-x", "gl-inland-y"), (*plan.beach, *plan.goal), strict=True)
    )
    rules.rule(["true"], [*(f"set-goal {name} {value}" for name, value in places.items()), "disable-self"])
    part = script("general/landing")
    if plan.harbour:
        head, mark, tail = part.partition("; guards-stay")
        part = head + _harbour(plan.harbour) + mark + tail
    if plan.guards:
        away = ("up-set-target-point gl-post-x", "up-remove-objects search-local object-data-distance g:<= gl-guarded")
        part = part.replace("; guards-stay\n", _guards(plan))
        part = part.replace("    ; guards-leave\n", "".join(f"    ({action})\n" for action in away))
    if plan.escort:
        # In front of the rules that turn the timer.
        head, mark, tail = part.partition("; Whoever stands near the beach is ashore.")
        part = head + _escort() + mark + tail
    if plan.counted:
        part = part.replace("    ; waits\n", "    (up-compare-goal gl-landing-left > 0)\n    ; waits\n")
        # In front of the rule that lets the ship sail.
        head, mark, tail = part.partition("; Step 3 waits until")
        part = head + _count(rules) + mark + tail
    if plan.waits:
        part = part.replace("    ; waits\n", "    (goal gl-landing-waits 0)\n")
        _wait_for(rules, plan.waits)
    return in_numbers("\n".join(rules.lines) + "\n\n" + part + (_spare(plan.spare) if plan.spare else ""))


def _count(rules: Rules) -> str:
    """Count down the voyages: set the count in front, and return the rule that lowers it."""
    rules.constant("gl-landing-left", 99)  # The training asks for it too (opponents.py), further down the script.
    rules.rule(["true"], ["up-modify-goal gl-landing-left g:= gl-landing-times", "disable-self"])
    lower = Rules()
    lower.rule(
        ["timer-triggered 6", "goal gl-landing-step 3", "up-compare-goal gl-time g:>= gl-landing-at"],
        ["up-modify-goal gl-landing-left c:- 1"],
    )
    return "\n".join(lower.lines) + "\n\n"


def _wait_for(rules: Rules, numbers: tuple[int, ...]) -> None:
    """Count down the triggers that the landing waits for."""
    rules.constant("gl-landing-waits", 130)
    rules.rule(["true"], [f"set-goal gl-landing-waits {len(numbers)}", "disable-self"])
    for number in numbers:
        rules.rule([f"event-detected trigger {number}"], ["up-modify-goal gl-landing-waits c:- 1", "disable-self"])


def _harbour(tile: Tile) -> str:
    """Return the rule that sends the ship to where its passengers are, while it has none.

    It also holds after the minute of a landing has come, because a Dock and its ship can be built later than that.
    """
    rules = Rules()
    rules.constant("gl-harbour-y", 108)
    rules.rule(
        ["timer-triggered 6", "goal gl-landing-step 0"],
        [
            f"set-goal gl-harbour-x {tile[0]}",
            f"set-goal gl-harbour-y {tile[1]}",
            "up-full-reset-search",
            "up-find-local c: transport-ship-class c: 1",
            "up-target-point gl-harbour-x action-move -1 -1",
        ],
    )
    return "\n".join(rules.lines) + "\n\n"


def _escort() -> str:
    """Return the rule that sends the warships with the transport."""
    rules = Rules()
    rules.rule(
        ["timer-triggered 6", "goal gl-landing-step 4", "up-compare-goal gl-time g:< gl-landing-at"],
        [
            "up-full-reset-search",
            "up-find-local c: warship-class c: 10",
            "up-target-point gl-beach-x action-attack-move -1 -1",
        ],
    )
    return "\n".join(rules.lines) + "\n\n"


def _guards(plan: Landing) -> str:
    """Return the rules that say how near to their post the guards stand. Nobody so near goes aboard."""
    rules = Rules()
    for name, value in {"gl-post-x": 122, "gl-post-y": 123, "gl-guarded": 124, "gl-guard-x": 127}.items():
        rules.constant(name, value)
    when = ["timer-triggered 6", "goal gl-landing-step 0", "up-compare-goal gl-time g:>= gl-landing-at"]
    post = (
        [f"set-goal gl-post-x {plan.post[0]}", f"set-goal gl-post-y {plan.post[1]}"]
        if plan.post
        else ["up-copy-point gl-post-x gl-home-x"]
    )
    rules.rule(
        when,
        [
            "up-full-reset-search",
            *post,
            "up-set-target-point gl-post-x",
            *(f"up-find-local c: {kind}-class c: 40" for kind in ("infantry", "archery", "cavalry")),
            "up-clean-search search-local object-data-distance search-order-asc",
            "set-goal gl-guarded 999",  # With no more soldiers than guards, nobody boards.
        ],
    )
    rules.rule(
        [*when, f"up-set-target-object search-local c: {plan.guards - 1}"],
        ["up-get-point position-object gl-guard-x", "up-get-point-distance gl-post-x gl-guard-x gl-guarded"],
    )
    return "\n".join(rules.lines) + "\n\n"


def _spare(tile: Tile) -> str:
    """Return the rules that move the landing to the second beach, when something of the person stands at the first."""
    rules = Rules()
    rules.rule(
        ["goal gl-landing-step 4"],
        [
            "up-full-reset-search",
            "up-set-target-point gl-beach-x",
            "up-filter-distance c: -1 c: 4",
            "up-find-remote c: building-class c: 1",
            "up-find-remote c: wall-class c: 1",
            "up-get-search-state gl-found",
        ],
    )
    rules.rule(
        ["goal gl-landing-step 4", "up-compare-goal gl-found-others > 0"],
        [f"set-goal gl-beach-x {tile[0]}", f"set-goal gl-beach-y {tile[1]}"],
    )
    return "\n".join(rules.lines) + "\n"
