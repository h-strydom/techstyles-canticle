"""A wave and those still out: who follows a thing, and how the last wave joins the next."""

from ror_missions.our_scripts import Rules
from ror_missions.settings import rome_id

GUARDS_WITHIN = 12  # So far those go who guard a thing or a place, in tiles. All others go 25.
HOLDS = 40  # So many a group of the game holds.
ROOM = 12  # For fewer than so many beside those still out no new wave leaves.


def join(rules: Rules, finds: list[str]) -> None:
    """Have those still out follow the new wave, so that nobody is left in the field without orders.

    It waits until the new wave has left and its mark, which those out still carry, is given to the new ones too. The
    group is then made of all who have it. This stands in front of the pick, so no rule of the same pass asks for a
    group that the game has not counted yet.
    """
    if not finds:  # The group is made anew with every wave, so nobody is ever left over.
        return
    rules.constant("gl-join", 328)
    rules.constant("joined", 1)  # The group of the wave, under a name of its own: nobody is picked here.
    rules.rule(["true"], ["set-goal gl-join 0", "disable-self"])
    out = ["up-full-reset-search", *finds, "up-remove-objects search-local object-data-group-flag != wave"]
    rules.rule(["goal gl-join 2"], [*out, "up-create-group 0 0 c: joined", "set-goal gl-join 0"])
    rules.rule(["goal gl-join 1", "goal gl-left 0"], ["set-goal gl-join 2"])


def joins_later(finds: list[str]) -> list[str]:
    """Return what the pick of a wave says, so that those out join it."""
    return ["set-goal gl-join 1"] if finds else []


def fit_the_group(rules: Rules, finds: list[str]) -> None:
    """Make the next wave as small as still fits into one group with those out. This stands before the pick.

    With room for fewer than a few he waits. What is taken off the size comes back after the pick (`give_back`).
    """
    if not finds:
        return
    for name, goal in {"gl-crowd": 489, "gl-cut": 455, "gl-crowd-found": 353}.items():
        rules.constant(name, goal)
    out = ["up-full-reset-search", *finds, "up-remove-objects search-local object-data-group-flag != wave"]
    rules.rule(["true"], [*out, "up-get-search-state gl-crowd-found", "set-goal gl-cut 0"])
    count = ["up-modify-goal gl-crowd g:= gl-crowd-found", "up-modify-goal gl-crowd g:+ gl-wave-size"]
    rules.rule(["true"], count)
    over = f"up-compare-goal gl-crowd c:> {HOLDS}"
    rules.rule([over, f"up-compare-goal gl-crowd-found c:> {HOLDS - ROOM}"], ["set-goal gl-free 0"])
    cut = ["up-modify-goal gl-cut g:= gl-crowd", f"up-modify-goal gl-cut c:- {HOLDS}"]
    rules.rule([over], [*cut, "up-modify-goal gl-wave-size g:- gl-cut"])


def give_back(rules: Rules, finds: list[str]) -> None:
    """Give the wave its size again."""
    if finds:
        rules.rule(["true"], ["up-modify-goal gl-wave-size g:+ gl-cut"])


def call(rules: Rules, thing: str, number: int) -> None:
    """Say in each pass whether the person has the thing: a trigger told it, or somebody saw it, and it is not back."""
    kind = rome_id(thing)
    for name, value in {"gl-called": 35, "gl-told": 36, "gl-kept-x": 83, "gl-kept-y": 84}.items():
        rules.constant(name, value)
    at_home = f"set-strategic-number sn-enemy-sighted-response-distance {GUARDS_WITHIN}"
    rules.rule(["true"], ["set-goal gl-told 0", at_home, "disable-self"])
    rules.rule([f"event-detected trigger {number}"], ["set-goal gl-told 1", "disable-self"])
    rules.rule(["true"], ["up-full-reset-search", f"up-find-remote c: {kind} c: 1", "up-get-search-state gl-found"])
    rules.rule(["up-compare-goal gl-found-others > 0"], ["set-goal gl-told 1"])
    rules.rule(["true"], ["up-modify-goal gl-called g:= gl-told", f"up-find-local c: {kind} c: 1"])
    rules.rule(["true"], ["up-get-search-state gl-found"])
    rules.rule(
        ["up-compare-goal gl-found > 0", "up-set-target-object search-local c: 0"],
        ["set-goal gl-called 0", "up-get-point position-object gl-kept-x"],
    )


def stay(rules: Rules) -> None:
    """Send a wave to the thing when it is his again, and keep it there."""
    rules.rule(
        ["timer-triggered 2", "goal gl-order 1", "goal gl-called 0"],
        [
            "up-copy-point gl-goal-x gl-kept-x",
            "up-modify-goal gl-wave-ends g:= gl-time",
            "up-modify-goal gl-wave-ends c:+ 900",
        ],
    )


def reach(rules: Rules) -> None:
    """Go to the thing itself and fight on the way. Whoever stands beside it gets it, and nobody can attack it."""
    seen = ["timer-triggered 2", "goal gl-order 1", "up-compare-goal gl-found-others > 0"]
    rules.rule(
        [*seen, "up-set-target-object search-remote c: 0"],
        ["up-get-point position-object gl-goal-x", "up-get-point-distance gl-own-x gl-goal-x gl-distance"],
    )
    rules.rule(
        [*seen, "up-compare-goal gl-distance <= 8"],
        ["up-target-point gl-goal-x action-attack-move -1 -1", "set-goal gl-order 0"],
    )
