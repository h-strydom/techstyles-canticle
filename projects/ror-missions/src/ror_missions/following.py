"""A wave that follows a thing of the person: it hears who has it, and goes to it."""

from ror_missions.our_scripts import Rules
from ror_missions.settings import rome_id

GUARDS_WITHIN = 12  # So far those go who guard a thing or a place, in tiles. All others go 25.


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
