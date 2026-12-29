"""A patrol walks a round over his own island the whole time (the user, 2026-12-29).

A few of his soldiers, one who shoots among them, go from place to place of the round with an attack-move, so they
fight what they meet, and a chase ends with the next order. They are marked like guards: no wave, landing or post takes
them. Who falls is replaced by a free soldier. When the town is attacked, they come home.
"""

from collections.abc import Mapping

from ror_missions.bowmen import CLASSES as SHOOTERS
from ror_missions.our_scripts import Rules, in_numbers
from ror_missions.sentries import SOLDIERS, guards_of
from ror_missions.settings import Settings

MEN = {"standard": 3, "moderate": 4, "hard": 5}
PATROL = 19  # The number of its group. The calls for help begin at 7 and count up (neighbours.py).
TIMER, EVERY = 7, 5  # The orders come every few seconds.
AT, STAYS = 4, 60  # So near to a place they are there; after so many seconds they go on anyway.
# A search state takes 4 goals and a point 2.
GOALS = {
    "gl-patrol-state": 286,
    "gl-patrol-shoot": 141,
    "gl-patrol-at-x": 277,
    "gl-patrol-at-y": 278,
    "gl-patrol-x": 122,
    "gl-patrol-y": 123,
    "gl-patrol-mark": 396,
    "gl-patrol-leg": 384,
    "gl-patrol-until": 386,
    "gl-patrol-lack": 387,
    "gl-patrol-men": 392,
    "gl-patrol-step": 394,
    "gl-patrol-away": 269,
}
GUARD_LINE = "(up-remove-objects search-local object-data-group-flag g:== gl-guard-mark)"
# The errands of the landed take every mark from that of the landed on for theirs, and the patrol's is a higher one.
ASHORE_LINE = "(up-remove-objects search-local object-data-group-flag < landed)"
OWN_LINE = "(up-remove-objects search-local object-data-group-flag g:== gl-patrol-mark)"
MINE = ["up-remove-objects search-local object-data-group-flag g:!= gl-patrol-mark"]


def kept_out(text: str) -> str:
    """Leave the patrol out of waves, landings and raids, where the guards are left out, and of the errands ashore."""
    own = in_numbers(OWN_LINE)  # The parts from files have numbers already.
    for line in (in_numbers(GUARD_LINE), in_numbers(ASHORE_LINE)):
        text = text.replace(line, f"{line}\n    {own}")
    return text


def _pick(finds: tuple[str, ...], most: str) -> list[str]:
    """Return the search for free soldiers, those nearest to his home first."""
    return [
        "up-full-reset-search",
        *finds,
        "up-remove-objects search-local object-data-group-flag > 0",
        "up-remove-objects search-local object-data-group-flag g:== gl-guard-mark",
        "up-set-target-point gl-home-x",
        "up-clean-search search-local object-data-distance search-order-asc",
        f"up-remove-objects search-local object-data-index {most}",
    ]


def patrol_start(rules: Rules, settings: Settings, levels: Mapping[str, str]) -> None:
    """Name the goals, and set them before anything asks for the mark."""
    if "patrols" not in settings:
        return
    if not guards_of(settings):
        raise ValueError("A patrol is left out where the guards are, so it needs guards.")
    rules.constant("patrol", PATROL)
    for name, goal in GOALS.items():
        rules.constant(name, goal)
    zeros = [f"set-goal gl-patrol-{name} 0" for name in ("step", "until", "away")]
    start = ["set-goal gl-patrol-mark -9", "set-goal gl-patrol-leg 1", *zeros, f"enable-timer {TIMER} {EVERY}"]
    rules.rule(["true"], [*start, "disable-self"])
    for level, fact in levels.items():
        rules.rule([fact], [f"set-goal gl-patrol-men {MEN[level]}", "disable-self"])


def patrol(rules: Rules, settings: Settings) -> None:
    """Add the rules that fill the patrol up and walk it. They stand after those that mark the guards."""
    if not (plan := settings.get("patrols")):
        return
    # A pass after the group, when the game counts it.
    rules.rule(["goal gl-patrol-step 1"], ["up-modify-group-flag 1 c: patrol", "set-goal gl-patrol-step 0"])
    count = ["up-full-reset-search", *SOLDIERS, *MINE, "up-get-search-state gl-patrol-state"]
    lack = ["up-modify-goal gl-patrol-lack g:= gl-patrol-men", "up-modify-goal gl-patrol-lack g:- gl-patrol-state"]
    rules.rule(["true"], [*count, *lack])
    # Guards first.
    free = ["goal gl-patrol-step 0", "goal gl-watch-mark 0", "up-compare-goal gl-watch-lack < 1"]
    free.append("up-compare-goal gl-patrol-lack > 0")
    make = ["up-create-group 0 0 c: patrol", "set-goal gl-patrol-mark patrol", "set-goal gl-patrol-step 1"]
    shoot = tuple(f"up-find-local c: {kind} c: 40" for kind in SHOOTERS)
    rules.rule(["true"], ["up-full-reset-search", *shoot, *MINE, "up-get-search-state gl-patrol-shoot"])
    none = [*free, "up-compare-goal gl-patrol-shoot < 1"]
    rules.rule(none, [*_pick(shoot, "c:>= 1"), "up-get-search-state gl-patrol-shoot"])
    rules.rule([*none, "up-compare-goal gl-patrol-shoot > 0"], make)
    rules.rule(free, [*_pick(SOLDIERS, "g:>= gl-patrol-lack"), *make])
    due = f"timer-triggered {TIMER}"
    for leg, (x, y) in enumerate(plan["round"], start=1):
        rules.rule([due, f"goal gl-patrol-leg {leg}"], [f"set-goal gl-patrol-x {x}", f"set-goal gl-patrol-y {y}"])
    rules.rule([due], ["set-goal gl-patrol-away 999", "up-full-reset-search", *SOLDIERS, *MINE])
    rules.rule(
        [due, "up-set-target-object search-local c: 0"],
        [
            "up-get-point position-object gl-patrol-at-x",
            "up-get-point-distance gl-patrol-at-x gl-patrol-x gl-patrol-away",
        ],
    )
    on = ["up-modify-goal gl-patrol-leg c:+ 1", "up-modify-goal gl-patrol-until g:= gl-time"]
    on.append(f"up-modify-goal gl-patrol-until c:+ {STAYS}")
    there = f"or (up-compare-goal gl-patrol-away <= {AT}) (up-compare-goal gl-time g:>= gl-patrol-until)"
    rules.rule([due, there], on)
    rules.rule([due, f"up-compare-goal gl-patrol-leg > {len(plan['round'])}"], ["set-goal gl-patrol-leg 1"])
    rules.rule([due, "town-under-attack"], ["up-copy-point gl-patrol-x gl-home-x"])
    order = ["up-full-reset-search", *SOLDIERS, *MINE, "up-target-point gl-patrol-x action-attack-move -1 -1"]
    rules.rule([due], order)
    rules.rule([due], [f"disable-timer {TIMER}", f"enable-timer {TIMER} {EVERY}"])
