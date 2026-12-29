"""A building that trains and that he raises himself sends its men on too (#4284).

The doors of the buildings of the start are known to the rules by their places (guards_home.py). Where a new one will
stand nobody knows, so the rules look at one building that trains in each pass, one after the other. Whoever stands idle
at its door walks to the nearest place where trained soldiers gather. A building that is raised again is found again.
"""

import math
from collections.abc import Sequence
from typing import NamedTuple

from ror_missions.conversion import switched
from ror_missions.our_scripts import Rules
from ror_missions.rally import AT_DOOR, Door
from ror_missions.shores import MAKERS

type Post = tuple[int, int]

# Points take two goals. 286 to 289 are those of a waiting food (opponents.py).
GOALS = {
    "gl-yard": 186,
    "gl-yard-x": 187,
    "gl-yard-y": 188,
    "gl-yard-to-x": 189,
    "gl-yard-to-y": 190,
    "gl-yard-d": 191,
    "gl-yard-best": 192,
    "gl-yard-due": 294,
    "gl-yard-found": 265,
    "gl-yard-others": 267,
    "gl-yard-ring": 295,
    "gl-yard-foe": 296,
}
FAR_OFF = 1000
ENEMY_NEAR = 16  # Tiles from a post.
CLASSES = ("infantry-class", "archery-class", "cavalry-class", "cavalry-archer-class", "siege-weapon-class")
SLINGERS = 944  # Their class (general/start.per). Looked for only where he has them: each kind costs rules.
AT_ONCE = 16  # Actions of one rule. A very long rule gives an error.


class Known(NamedTuple):
    """What the rules know of those whom he trains, where no building of the start is."""

    gathers: Sequence[tuple[Post, int]]  # Each place with the tiles within which a man stands at it.
    doors: Sequence[Door]
    guards: Sequence[Post]  # Where soldiers start who guard a door.
    beaches: Sequence[Post]
    stays: bool = False  # Whether he has marked guards (sentries.py).
    own: Sequence[str | int] = CLASSES  # The classes of his soldiers.


def built_later(rules: Rules, known: Known) -> None:
    """Add the rules, none for who has no place where trained soldiers gather."""
    gathers, doors = known.gathers, known.doors
    if not gathers:
        return
    for name, goal in GOALS.items():
        rules.constant(name, goal)
    start = [f"set-goal {name} 0" for name in GOALS]  # All are set before a rule reads one.
    rules.rule(["true"], [*start, "disable-self"])
    forms = [form for name in sorted(MAKERS) for form in switched((name,), "buildings")]
    finds = ["up-full-reset-search", *(f"up-find-local c: {form} c: 40" for form in forms)]
    for start in range(0, len(finds), AT_ONCE):  # What a search found stays for the next rule.
        rules.rule(["up-compare-goal gl-yard >= 0"], finds[start : start + AT_ONCE])  # Always: it names its goal.
    rules.rule(["true"], ["set-goal gl-yard-due 0"])
    here = ["up-get-point position-object gl-yard-x", "set-goal gl-yard-due 1", "up-modify-goal gl-yard c:+ 1"]
    rules.rule(["up-set-target-object search-local g: gl-yard"], here)
    rules.rule(["goal gl-yard-due 0"], ["set-goal gl-yard 0"])
    due = "goal gl-yard-due 1"
    for door in doors:  # Those of the start have rules of their own.
        stands = [due, f"goal gl-yard-x {door.spot[0]}", f"goal gl-yard-y {door.spot[1]}"]
        rules.rule(stands, ["set-goal gl-yard-due 0"])
    rules.rule([due], [f"set-goal gl-yard-best {FAR_OFF}"])
    for (x, y), ring in gathers:
        look = [f"set-goal gl-back-x {x}", f"set-goal gl-back-y {y}"]
        rules.rule([due], [*look, "up-get-point-distance gl-yard-x gl-back-x gl-yard-d"])
        nearer = [f"set-goal gl-yard-to-x {x}", f"set-goal gl-yard-to-y {y}", f"set-goal gl-yard-ring {ring + 1}"]
        closer = [due, "up-compare-goal gl-yard-d g:< gl-yard-best"]
        rules.rule(closer, [*nearer, "up-modify-goal gl-yard-best g:= gl-yard-d"])
    look = [
        "up-full-reset-search",
        "up-set-target-point gl-yard-x",
        f"up-filter-distance c: -1 c: {ENEMY_NEAR}",
        *(f"up-find-remote c: {kind} c: 40" for kind in CLASSES),
        "up-get-search-state gl-yard-found",
        "up-modify-goal gl-yard-foe g:= gl-yard-others",
    ]
    rules.rule([due], look)
    _send(rules, known)


def _send(rules: Rules, known: Known) -> None:
    actions = [
        "up-full-reset-search",
        "up-set-target-point gl-yard-x",
        f"up-filter-distance c: -1 c: {AT_DOOR}",
        *(f"up-find-local c: {kind} c: 40" for kind in known.own),
        "up-remove-objects search-local object-data-action != -1",
        "up-remove-objects search-local object-data-group-flag > 0",
        *(["up-remove-objects search-local object-data-group-flag g:== gl-stay-mark"] if known.stays else []),
    ]
    for x, y in known.guards:  # Who guards a door from the start stays, also where a new building stands beside him.
        if any(math.dist((x, y), door.spot) <= door.wide + 1 for door in known.doors):
            actions += [f"set-goal gl-back-x {x}", f"set-goal gl-back-y {y}", "up-set-target-point gl-back-x"]
            actions.append("up-remove-objects search-local object-data-distance c:<= 1")
    actions += [
        "up-set-target-point gl-yard-to-x",
        "up-remove-objects search-local object-data-distance g:<= gl-yard-ring",
    ]
    for x, y in known.beaches:
        actions += [f"set-goal gl-back-x {x}", f"set-goal gl-back-y {y}", "up-set-target-point gl-back-x"]
        actions.append("up-remove-objects search-local object-data-distance g:< gl-ashore")
    actions += ["up-set-target-point gl-yard-to-x", "up-target-point gl-yard-to-x action-move -1 -1"]
    for start in range(0, len(actions), AT_ONCE):
        rules.rule(["goal gl-yard-due 1", "up-compare-goal gl-yard-foe <= 0"], actions[start : start + AT_ONCE])
