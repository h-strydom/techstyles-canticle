"""Sends soldiers who stand at home back to their post when no enemy is near it any more.

A guard fights what comes near and goes back (rules/README.md). The game lets him go to who shoots at him, and there he
stays, so you could draw guards away from what they guard. The posts are where his soldiers stand at the start, and
the buildings that train them. Who is in a wave or a landing is marked and left alone, and so is who still does
something. Not seen in the game.
"""

import math
from collections.abc import Sequence

from ror_missions.camps import BUILDINGS, CAPTURED, SCENERY, WALLS
from ror_missions.conversion import left_out
from ror_missions.names import object_name
from ror_missions.originals import Player
from ror_missions.our_scripts import Rules

AFTER = 25  # Seconds with no enemy near a post, and between two orders to go back.
ENEMY_NEAR = 16  # Tiles from a post.
THERE = 6  # Tiles. Who is so near to a post stands at it.
STRAYED = 30  # Tiles. Who is farther from a post than this, or than he goes to help, is not called back to it.
CLASSES = ("infantry-class", "archery-class", "cavalry-class", "cavalry-archer-class", "siege-weapon-class")
TRAINS = frozenset({"Town Center", "Barracks", "Archery Range", "Stable", "Siege Workshop", "Academy"})
NO_SOLDIER = BUILDINGS | WALLS | SCENERY | CAPTURED | {"Villager", "Light Transport", "Heavy Transport", "Fishing Boat"}
SINCE = 300  # From here on one goal for each post: the last second at which an enemy was near, or an order was given.
POINT = 298  # Two goals hold the post that is looked at.
QUIET = 297

type Post = tuple[int, int]


def home_posts(player: Player) -> list[Post]:
    """Give the places where his soldiers stand at the start, and where they are trained."""
    things = [thing for thing in player.objects if not left_out(thing.kind)]
    soldiers = [thing for thing in things if object_name(thing.kind) not in NO_SOLDIER]
    makers = [thing for thing in things if object_name(thing.kind) in TRAINS]
    found = list[Post]()
    for thing in (*soldiers, *makers):
        place = int(thing.x), int(thing.y)
        if all(math.dist(place, post) > THERE for post in found):
            found.append(place)
    return found


def going_home(places: Sequence[Post], helps: int) -> str:
    """Return the rules of all posts of one opponent. They need `gl-time`."""
    if not places:
        return ""
    far = max(STRAYED, helps)
    rules = Rules()
    rules.constant("gl-quiet", QUIET)
    rules.constant("gl-back-x", POINT)
    rules.constant("gl-back-y", POINT + 1)
    for number, post in enumerate(places):
        since = f"gl-back-{number}"
        rules.constant(since, SINCE + number)
        here = [f"set-goal gl-back-x {post[0]}", f"set-goal gl-back-y {post[1]}", "up-set-target-point gl-back-x"]
        rules.rule(
            ["true"],
            [
                "up-full-reset-search",
                *here,
                f"up-filter-distance c: -1 c: {ENEMY_NEAR}",
                *(f"up-find-remote c: {kind} c: 40" for kind in CLASSES),
                "up-get-search-state gl-found",
            ],
        )
        rules.rule(["up-compare-goal gl-found-others > 0"], [f"up-modify-goal {since} g:= gl-time"])
        rules.rule(["true"], ["up-modify-goal gl-quiet g:= gl-time", f"up-modify-goal gl-quiet g:- {since}"])
        due = f"up-compare-goal gl-quiet c:>= {AFTER}"
        rules.rule(
            [due],
            [
                "up-full-reset-search",
                *here,
                f"up-filter-distance c: {THERE} c: {far}",
                *(f"up-find-local c: {kind} c: 40" for kind in CLASSES),
                "up-remove-objects search-local object-data-action != -1",
                "up-remove-objects search-local object-data-group-flag != -2",
            ],
        )
        # Who stands at another post stays there.
        for other in places:
            if other != post and math.dist(other, post) <= far + THERE:
                rules.rule(
                    [due],
                    [
                        f"set-goal gl-back-x {other[0]}",
                        f"set-goal gl-back-y {other[1]}",
                        "up-set-target-point gl-back-x",
                        f"up-remove-objects search-local object-data-distance < {THERE}",
                    ],
                )
        rules.rule(
            [due],
            [*here, "up-target-point gl-back-x action-move -1 -1", f"up-modify-goal {since} g:= gl-time"],
        )
    return "\n".join(rules.lines).strip("\n")
