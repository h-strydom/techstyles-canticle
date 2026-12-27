"""Writes the part of a script that sends warships beside the waves of an army."""

from ror_missions.our_scripts import Rules, script
from ror_missions.settings import Fleet
from ror_missions.waves import targets

type Tile = tuple[int, int]


def fleet(plan: Fleet, water: Tile) -> str:
    """Return the part of the script. `water` is where the ships go while they see no target."""
    rules = Rules()
    rules.rule(
        ["true"],
        [
            f"set-goal gl-fleet-camp-x {water[0]}",
            f"set-goal gl-fleet-camp-y {water[1]}",
            "up-modify-goal gl-fleet-at g:= gl-fleet-starts",
            "up-modify-goal gl-fleet-pause g:= gl-fleet-rests",
            "up-modify-goal gl-fleet-size g:= gl-fleet-holds",
            "enable-timer 5 6",
            "disable-self",
        ],
    )
    # The group is counted only in the next run, so its orders stand in front of the one who makes it.
    rules.rule(
        ["timer-triggered 5"],
        ["up-full-reset-search", "up-set-group search-local c: fleet"],
    )
    rules.rule(
        ["timer-triggered 5", "up-group-size c: fleet > 0", "up-set-target-object search-local c: 0"],
        [
            "up-get-point position-object gl-fleet-own-x",
            "up-set-target-point gl-fleet-own-x",
            "up-copy-point gl-fleet-goal-x gl-fleet-camp-x",
            "up-reset-search 0 0 1 1",
            "up-filter-distance c: -1 c: -1",
            *targets(plan.get("at", ["docks", "boats", "warships"])),
            "up-clean-search search-remote object-data-distance search-order-asc",
            "up-get-search-state gl-found",
        ],
    )
    rules.rule(
        ["timer-triggered 5", "up-group-size c: fleet > 0", "up-compare-goal gl-found-others > 0"],
        ["up-target-objects 0 action-default -1 -1"],
    )
    rules.rule(
        ["timer-triggered 5", "up-group-size c: fleet > 0", "up-compare-goal gl-found-others < 1"],
        ["up-target-point gl-fleet-camp-x action-attack-move -1 -1"],
    )
    rules.rule(
        ["timer-triggered 5", "up-compare-goal gl-time g:>= gl-fleet-at"],
        [
            "up-reset-group c: fleet",
            "up-full-reset-search",
            "up-find-local c: warship-class g: gl-fleet-size",
            "up-create-group 0 gl-fleet-size c: fleet",
            "up-modify-goal gl-fleet-at g:= gl-time",
            "up-modify-goal gl-fleet-at g:+ gl-fleet-pause",
        ],
    )
    rules.rule(["timer-triggered 5"], ["disable-timer 5", "enable-timer 5 6"])
    return script("general/fleet") + "\n".join(rules.lines)
