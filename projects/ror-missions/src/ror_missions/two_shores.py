"""Lets a transport go to where the person is, when he may be on one of two lands that no way on foot joins.

In Vengeance every voyage went to the wall of Babylon, and a player who stayed in the west never met one (the person,
2026-12-30). Before each voyage the script looks, with what it has seen, around the goal of each shore. It goes where
something of the person is. When that is so for both or for neither, it takes turns, and begins with the second.
"""

from dataclasses import dataclass

from ror_missions.our_scripts import Rules

type Tile = tuple[int, int]
SEEN_WITHIN = 30  # Tiles around the goal of a shore.
MARCHES = 45  # So far from the goal of the shore of the voyage a landed man still takes up an errand, in tiles.
KINDS = ("building", "villager", "infantry", "archery", "cavalry")
GOALS = {"gl-side": 179, "gl-sailed": 467, "gl-seen-there": 256}
DUE = ["timer-triggered 6", "goal gl-landing-step 0", "up-compare-goal gl-time g:>= gl-landing-at"]


@dataclass(frozen=True)
class Shore:
    """The second land: its beach, where the landed march, and what lies across the water from there."""

    beach: Tile
    goal: Tile
    spare: Tile | None = None
    off: tuple[tuple[int, int, int], ...] = ()
    looks: tuple[Tile, ...] = ()


def _set(name: str, tile: Tile) -> list[str]:
    return [f"set-goal {name}-x {tile[0]}", f"set-goal {name}-y {tile[1]}"]


def _look(goal: Tile) -> list[str]:
    """Return the actions that count what the script sees of the person around a place."""
    return [
        "up-full-reset-search",
        *_set("gl-inland", goal),
        "up-set-target-point gl-inland-x",
        f"up-filter-distance c: -1 c: {SEEN_WITHIN}",
        *(f"up-find-remote c: {kind}-class c: 1" for kind in KINDS),
        "up-get-search-state gl-found",
    ]


def declare(rules: Rules) -> None:
    """Name the goals and set them. It stands before every rule that asks which land a voyage goes to."""
    for name, goal in GOALS.items():
        rules.constant(name, goal)
    rules.rule(["true"], ["set-goal gl-side 0", "set-goal gl-sailed 0", "set-goal gl-seen-there 0", "disable-self"])


def chosen(first: tuple[Tile, Tile], other: Shore) -> str:
    """Return the rules that choose the shore of a voyage. `first` is the beach and the goal of the usual one."""
    rules = Rules()
    rules.rule(["goal gl-landing-step 4"], ["up-modify-goal gl-sailed g:= gl-side"])
    rules.rule(DUE, ["set-goal gl-side 1", "up-modify-goal gl-side g:- gl-sailed", "set-goal gl-seen-there 0"])
    rules.rule(DUE, _look(first[1]))
    rules.rule([*DUE, "up-compare-goal gl-found-others > 0"], ["set-goal gl-seen-there 1"])
    rules.rule(DUE, _look(other.goal))
    only_there = [*DUE, "up-compare-goal gl-found-others > 0", "goal gl-seen-there 0"]
    rules.rule(only_there, ["set-goal gl-side 1"])
    only_here = [*DUE, "up-compare-goal gl-found-others < 1", "goal gl-seen-there 1"]
    rules.rule(only_here, ["set-goal gl-side 0"])
    # The place of the round was one of the other land, and would hold for up to a minute.
    rules.rule([*DUE, "up-compare-goal gl-side g:!= gl-sailed"], ["set-goal gl-round-until 0"])
    for side, (beach, goal) in enumerate((first, (other.beach, other.goal))):
        places = [*_set("gl-beach", beach), *_set("gl-inland", goal), *_set("gl-water", beach)]
        rules.rule([*DUE, f"goal gl-side {side}"], places)
    return "\n".join(rules.lines) + "\n\n"
