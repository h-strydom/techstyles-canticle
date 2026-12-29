"""Small late attacks from a city that otherwise only guards a thing (#4308).

Babylon of the Raid on Babylon has no villagers. Its buildings bring resources (trickle.py), it trains soldiers, and
late in the mission a few of them walk out against the person, never so many that too few stand at home. When the person
takes the thing, whoever is out belongs to the wave that goes after it (waves.py).
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import MINUTE, Raids, Settings

RAID = 7  # The group of a raid. No other group of our scripts has this number.
FEWEST = 3  # So few are not worth a raid.
LASTS = 10 * MINUTE  # Then whoever is left goes home.
BETWEEN = 10  # Seconds between two orders.
# Not Priests: they stay with the thing.
SOLDIERS = tuple(
    f"up-find-local c: {name}-class c: 40" for name in ("infantry", "archery", "cavalry", "cavalry-archer")
)
GOALS = {"gl-raid-at": 499, "gl-raid-size": 500, "gl-raid-ends": 501, "gl-raid-now": 502}
POINTS = {"gl-raid-x": 503, "gl-raid-y": 504, "gl-raid-foe-x": 505, "gl-raid-foe-y": 506}


def takes_all(rules: Rules, settings: Settings) -> None:
    """Have a wave that goes after the thing take everybody, also who was trained since for raids.

    Its rules stand before those of the pick.
    """
    if "raids" in settings:
        everybody = ["up-modify-goal gl-wave-size g:= gl-ready", "up-modify-goal gl-wave-size c:max 1"]
        rules.rule(["goal gl-called 1"], everybody)


def raids(settings: Settings, levels: dict[str, str]) -> str:
    """Return the rules of the raids, none for who has none. `levels` names the fact of each level, the easiest first.

    They stand after those of the waves, which say whether the person has the thing.
    """
    if not (plan := settings.get("raids")):
        return ""
    rules = Rules()
    for name, value in (GOALS | POINTS | {"raid": RAID}).items():
        rules.constant(name, value)
    rules.rule(["true"], ["set-goal gl-raid-ends 0", f"enable-timer 7 {BETWEEN}", "disable-self"])
    for fact, first in zip(levels.values(), plan["first"], strict=True):
        due = [f"set-goal gl-raid-at {round(first * MINUTE)}", f"set-goal gl-raid-size {plan['size'][0]}"]
        rules.rule([fact], [*due, "disable-self"])
    _pick(rules, plan)
    _march(rules)
    _end(rules)
    return "\n".join(rules.lines)


def _pick(rules: Rules, plan: Raids) -> None:
    spared = "up-remove-objects search-local object-data-group-flag == guard"  # `keep` of them (sentries.py).
    count = ["up-full-reset-search", *SOLDIERS, spared, "up-get-search-state gl-found"]
    free = ["up-modify-goal gl-raid-now g:= gl-found", "up-modify-goal gl-raid-now g:- gl-sentry-lack"]
    rules.rule(["true"], [*count, *free, "up-modify-goal gl-raid-now g:min gl-raid-size"])
    due = [
        "goal gl-called 0",
        "up-compare-goal gl-time g:>= gl-raid-at",
        f"up-compare-goal gl-raid-now c:>= {FEWEST}",
    ]
    nearest = ["up-set-target-point gl-camp-x", "up-clean-search search-local object-data-distance search-order-asc"]
    pick = [
        "up-modify-group-flag 0 c: raid",
        "up-reset-group c: raid",
        "up-full-reset-search",
        *SOLDIERS,
        "up-remove-objects search-local object-data-group-flag == guard",
        *nearest,
        "up-remove-objects search-local object-data-index g:>= gl-raid-now",
        "up-create-group 0 0 c: raid",
        "up-modify-group-flag 1 c: raid",
    ]
    rules.rule(due, pick)
    after = [
        "up-modify-goal gl-raid-ends g:= gl-time",
        f"up-modify-goal gl-raid-ends c:+ {LASTS}",
        "up-modify-goal gl-raid-at g:= gl-time",
        f"up-modify-goal gl-raid-at c:+ {round(plan['pause'] * MINUTE)}",
        f"up-modify-goal gl-raid-size c:+ {plan['grows']}",
        f"up-modify-goal gl-raid-size c:min {plan['size'][1]}",
    ]
    rules.rule(due, after)


def _march(rules: Rules) -> None:
    out = ["timer-triggered 7", "up-group-size c: raid > 0", "up-compare-goal gl-time g:< gl-raid-ends"]
    look = [
        "up-full-reset-search",
        "up-set-group search-local c: raid",
        "up-set-target-object search-local c: 0",
        "up-get-point position-object gl-raid-x",
        "up-set-target-point gl-raid-x",
        "up-copy-point gl-raid-foe-x gl-camp-x",
        "up-find-remote c: building-class c: 40",
        "up-find-remote c: villager-class c: 40",
        "up-clean-search search-remote object-data-distance search-order-asc",
    ]
    rules.rule(out, [*look, "up-get-search-state gl-found"])
    seen = ["up-set-target-object search-remote c: 0"]
    rules.rule([*out, "up-compare-goal gl-found-others > 0", *seen], ["up-get-point position-object gl-raid-foe-x"])
    rules.rule(out, ["up-target-point gl-raid-foe-x action-attack-move -1 -1"])
    rules.rule(["timer-triggered 7"], ["disable-timer 7", f"enable-timer 7 {BETWEEN}"])


def _end(rules: Rules) -> None:
    """Send home who has been out too long, and give up the group when the thing is taken."""
    leave = ["up-modify-group-flag 0 c: raid", "up-reset-group c: raid"]
    rules.rule(
        ["up-compare-goal gl-time g:>= gl-raid-ends", "up-group-size c: raid > 0", "goal gl-called 0"],
        [
            "up-full-reset-search",
            "up-set-group search-local c: raid",
            "up-target-point gl-home-x action-move -1 -1",
            *leave,
        ],
    )
    rules.rule(["goal gl-called 1"], leave)
