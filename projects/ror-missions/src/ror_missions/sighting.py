"""Remembers for whoever attacks nobody before he has seen a target that he did, and where (#4319).

Asked anew in each pass, a target had to be in sight at the very moment when the wave was due and large enough, and on
a map where he lost sight of you no wave ever left (the Raid on Babylon).
"""

from ror_missions.our_scripts import Rules

SEEN = ["goal gl-seen 1"]  # What a wave of his waits for.
NEAR = 8  # Tiles. So near to where he saw somebody a wave has looked.


def remember(rules: Rules, person: int, searches: list[str]) -> list[str]:
    """Write the rules that look for a target until and after the first one, and give what a wave waits for.

    `searches` find his targets, among what `person` owns: his own guards and villagers see others too.
    """
    for name, goal in {"gl-seen": 408, "gl-seen-x": 398, "gl-seen-y": 399, "gl-gave-up": 409}.items():
        rules.constant(name, goal)
    rules.rule(["true"], ["set-goal gl-seen 0", "set-goal gl-gave-up 0", "disable-self"])
    focus = f"set-strategic-number sn-focus-player-number {person}"
    rules.rule(["true"], [focus, "up-full-reset-search", *searches, "up-get-search-state gl-found"])
    there = ["up-compare-goal gl-found-others > 0", "up-set-target-object search-remote c: 0"]
    rules.rule(there, ["up-get-point position-object gl-seen-x", "set-goal gl-seen 1"])
    return SEEN


def heading(rules: Rules) -> None:
    """Send a wave that sees nobody to where he last saw one. It stands in front of the search for targets."""
    rules.rule(["goal gl-left 2"], ["set-goal gl-gave-up 0"])  # Behind wave.per, where no 1 is left.
    due = ["timer-triggered 2", "goal gl-order 1"]
    rules.rule([*due, "goal gl-gave-up 0"], ["up-copy-point gl-goal-x gl-seen-x"])
    rules.rule([*due, "goal gl-gave-up 1"], ["up-copy-point gl-goal-x gl-home-x"])


def looked(rules: Rules) -> None:
    """Send it home once it has looked there and found nobody. It stands behind the search for targets."""
    there = ["timer-triggered 2", "goal gl-order 1", "goal gl-gave-up 0", "up-compare-goal gl-found-others < 1"]
    rules.rule(there, ["up-get-point-distance gl-own-x gl-seen-x gl-distance"])
    near = [*there, f"up-compare-goal gl-distance <= {NEAR}"]
    rules.rule(near, ["set-goal gl-gave-up 1", "up-copy-point gl-goal-x gl-home-x"])
