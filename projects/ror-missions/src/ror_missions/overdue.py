"""A wave that is long overdue leaves with the men there are, so that no attacker stops for good."""

from ror_missions.our_scripts import Rules

FEW = 3  # So few still make a wave that is a whole pause late.
PRICE, PRICED = 1000, ("wood", "gold", "stone")  # What a Wonder costs (tree.json).


def a_few_go(rules: Rules, least: int, seen: list[str]) -> None:
    """Send the men he has when a wave is a whole pause late, `least` seconds at least (#4309).

    Room, gold or anything else may run short.
    """
    for name, goal in {"gl-overdue": 496, "gl-short": 497}.items():
        rules.constant(name, goal)
    rules.rule(["true"], ["set-goal gl-short 0", "disable-self"])
    due = [f"up-modify-goal gl-overdue {how}" for how in ("g:= gl-pause", f"c:max {least}", "g:+ gl-next-wave")]
    rules.rule(["true"], due)
    late = [
        "up-compare-goal gl-time g:>= gl-overdue",
        *seen,  # Who still waits for a war or a town keeps the size of his wave.
        "goal gl-left 0",
        "goal gl-short 0",
        f"up-compare-goal gl-ready c:>= {FEW}",
        "up-compare-goal gl-ready g:< gl-wave-size",
    ]
    rules.rule(late, ["up-modify-goal gl-short g:= gl-wave-size", "up-modify-goal gl-wave-size g:= gl-ready"])
    # More men came before it left: it is as large as planned again.
    back = ["up-compare-goal gl-short > 0", "goal gl-left 0", "up-compare-goal gl-ready g:>= gl-short"]
    rules.rule(back, ["up-modify-goal gl-wave-size g:= gl-short", "set-goal gl-short 0"])


def no_wait_with_a_wonder(rules: Rules) -> None:
    """On Hard nothing holds the wave of whoever has begun his Wonder or has its price (#4325).

    His stores then serve his soldiers, and survivors counted against the most that he trains. `gl-patience` is the
    time for which they hold the next wave (waves.py).
    """
    for has in (["up-compare-goal gl-wonder-state >= 1"], [f"{each}-amount >= {PRICE}" for each in PRICED]):
        rules.rule(["difficulty <= 1", *has], ["set-goal gl-patience 0"])
