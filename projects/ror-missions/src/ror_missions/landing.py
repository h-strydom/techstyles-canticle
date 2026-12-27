"""Writes the part of a script that lands soldiers from a transport, again and again.

The Rise of Rome and The First Punic War have it. The game has not yet shown all of it (tries.md, "Landing").
"""

from dataclasses import dataclass

from ror_missions.our_scripts import Rules, in_numbers, script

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
    inland: int = 40  # Whoever is so near to the beach is ashore.
    escort: bool = False  # The warships go with the ship.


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
    text = "\n".join(rules.lines) + "\n\n" + script("general/landing")
    if plan.escort:
        rules.lines = []
        rules.rule(
            ["timer-triggered 6", "goal gl-landing-step 4", "up-compare-goal gl-time g:< gl-landing-at"],
            [
                "up-full-reset-search",
                "up-find-local c: warship-class c: 10",
                "up-target-point gl-beach-x action-attack-move -1 -1",
            ],
        )
        # In front of the rules that turn the timer.
        head, mark, tail = text.partition("; Whoever stands near the beach is ashore.")
        text = head + "\n".join(rules.lines) + "\n\n" + mark + tail
    return in_numbers(text)
