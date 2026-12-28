"""Sends soldiers who stand at home back to their post when no enemy is near it any more.

A guard fights what comes near and goes back (rules/README.md). The game lets him go to who shoots at him, and there he
stays, so you could draw guards away from what they guard. The posts are where his soldiers stand at the start, and
the buildings that train them. Who is in a wave or a landing is marked and left alone, and so is who still does
something or stands where a transport sets soldiers ashore.

Trained soldiers do not stay beside the building that trained them: the post for them is a place with room near it
(rally.py), so that villagers get through (#4284).

A man belongs to the post nearest to him. A script cannot compare two distances, so each post calls in narrow rings,
and leaves out of a ring whoever is nearer to another post than the ring begins. So only a post that is nearly as near
as his nearest one calls him.

Seen in the game on the Acropolis: guards 16 and 20 tiles away walked back 25 seconds after the fight. A landing was
not seen, and neither were the rings.
"""

import math
from collections.abc import Sequence

from ror_missions.camps import BUILDINGS, CAPTURED, SCENERY, WALLS
from ror_missions.conversion import left_out
from ror_missions.names import object_name
from ror_missions.originals import Player
from ror_missions.our_scripts import Rules
from ror_missions.rally import AT_DOOR, FAR
from ror_missions.shores import WARSHIPS

AFTER = 25  # Seconds with no enemy near a post, and between two orders to go back.
ENEMY_NEAR = 16  # Tiles from a post.
THERE = 10  # Tiles. Who is so near to a post stands at it, and places so near to each other are one post.
RING = 3  # Tiles. No post calls a man who has another one so much nearer.
STRAYED = 30  # Tiles. Who is farther from a post than this, or than he goes to help, is not called back to it.
CLASSES = ("infantry-class", "archery-class", "cavalry-class", "cavalry-archer-class", "siege-weapon-class")
TRAINS = frozenset({"Town Center", "Barracks", "Archery Range", "Stable", "Siege Workshop", "Academy"})
NO_SOLDIER = (
    BUILDINGS
    | WALLS
    | SCENERY
    | CAPTURED
    | {"Villager", "Trade Boat", "Light Transport", "Heavy Transport", "Fishing Boat"}
    | WARSHIPS
)
# From these numbers on one goal for each post, so there can be 30 of them.
SEEN = 300  # The last second at which an enemy was near it.
CALLED = 330  # The last second at which it gave the order to come back.
BUSY = 360  # Tiles around it that other posts leave alone, because it had an enemy near. 0 when it has had peace.
POINT = 298  # Two goals hold the post that is looked at.
QUIET = 297
AT_ONCE = 16  # Actions of one rule. A very long rule gives an error.

type Post = tuple[int, int]


def home_posts(player: Player, gathers: Sequence[Post] = (), reach: float = FAR) -> list[Post]:
    """Give the places where his soldiers stand at the start, and where those gather whom he trains.

    `gathers` are places with room (rally.py). A building that trains and has none of them within `reach` stays a post.
    """
    things = [thing for thing in player.objects if not left_out(thing.kind)]
    soldiers = [thing for thing in things if object_name(thing.kind) not in NO_SOLDIER]
    makers = [thing for thing in things if object_name(thing.kind) in TRAINS]
    found = list[Post]()
    alone = [t for t in makers if all(math.dist((t.x, t.y), each) > reach for each in gathers)]
    for thing in (*soldiers, *alone):
        place = int(thing.x), int(thing.y)
        if all(math.dist(place, post) > THERE for post in found):
            found.append(place)
    return [*found, *gathers]


def going_home(
    places: Sequence[Post],
    helps: int,
    beaches: Sequence[Post] = (),
    gathers: Sequence[tuple[Post, int]] = (),
    doors: Sequence[tuple[Post, Post]] = (),
) -> str:
    """Return the rules of all posts of one opponent. They need `gl-time`, and with beaches `gl-ashore`."""
    if not places:
        return ""
    rules = Rules()
    rules.constant("gl-quiet", QUIET)
    rules.constant("gl-back-x", POINT)
    rules.constant("gl-back-y", POINT + 1)
    for number in range(len(places)):
        for name, first in (("seen", SEEN), ("called", CALLED), ("busy", BUSY)):
            rules.constant(f"gl-{name}-{number}", first + number)
    # All posts look before any of them calls, so that each call knows which others have an enemy near.
    for number, post in enumerate(places):
        _look(rules, number, post)
    for number in range(len(places)):
        _call(rules, number, _with_radius(places, gathers), max(STRAYED, helps), beaches)
        _clear(rules, number, places[number], [door for door, place in doors if place == places[number]], beaches)
    return "\n".join(rules.lines).strip("\n")


def _at(place: Post) -> list[str]:
    return [f"set-goal gl-back-x {place[0]}", f"set-goal gl-back-y {place[1]}", "up-set-target-point gl-back-x"]


def _look(rules: Rules, number: int, post: Post) -> None:
    seen, busy = f"gl-seen-{number}", f"gl-busy-{number}"
    rules.rule(
        ["true"],
        [
            "up-full-reset-search",
            *_at(post),
            f"up-filter-distance c: -1 c: {ENEMY_NEAR}",
            *(f"up-find-remote c: {kind} c: 40" for kind in CLASSES),
            "up-get-search-state gl-found",
        ],
    )
    rules.rule(["up-compare-goal gl-found-others > 0"], [f"up-modify-goal {seen} g:= gl-time"])
    rules.rule(
        ["true"],
        [
            "up-modify-goal gl-quiet g:= gl-time",
            f"up-modify-goal gl-quiet g:- {seen}",
            f"set-goal {busy} {ENEMY_NEAR}",
        ],
    )
    rules.rule([f"up-compare-goal gl-quiet c:>= {AFTER}"], [f"set-goal {busy} 0"])


def _with_radius(places: Sequence[Post], gathers: Sequence[tuple[Post, int]]) -> list[tuple[Post, int]]:
    """Give each post with the tiles within which a man stands at it."""
    nearer = dict(gathers)
    return [(place, nearer.get(place, THERE)) for place in places]


def _clear(rules: Rules, number: int, post: Post, doors: Sequence[Post], beaches: Sequence[Post]) -> None:
    """Send to a place with room whoever stands idle at a door of its buildings.

    A man at a door never counts as there, also where a post of guards is near (seen on the Acropolis, #4284).
    """
    for door in doors:
        actions = [
            "up-full-reset-search",
            *_at(door),
            f"up-filter-distance c: -1 c: {AT_DOOR}",
            *(f"up-find-local c: {kind} c: 40" for kind in CLASSES),
            "up-remove-objects search-local object-data-action != -1",
            "up-remove-objects search-local object-data-group-flag > 0",
        ]
        for beach in beaches:
            actions += [*_at(beach), "up-remove-objects search-local object-data-distance g:< gl-ashore"]
        actions += [*_at(post), "up-target-point gl-back-x action-move -1 -1"]
        for start in range(0, len(actions), AT_ONCE):
            rules.rule([f"goal gl-busy-{number} 0"], actions[start : start + AT_ONCE])


def _call(rules: Rules, number: int, places: Sequence[tuple[Post, int]], far: int, beaches: Sequence[Post]) -> None:
    """Call to one post whoever stands idle and alone, ring by ring."""
    (post, radius), called = places[number], f"gl-called-{number}"
    rules.rule(["true"], ["up-modify-goal gl-quiet g:= gl-time", f"up-modify-goal gl-quiet g:- {called}"])
    due = [f"goal gl-busy-{number} 0", f"up-compare-goal gl-quiet c:>= {AFTER}"]
    for low in range(radius, far, RING):
        high = min(low + RING, far)
        actions = [
            "up-full-reset-search",
            *_at(post),
            f"up-filter-distance c: {low} c: {high}",
            *(f"up-find-local c: {kind} c: 40" for kind in CLASSES),
            "up-remove-objects search-local object-data-action != -1",
            # Without a mark it reads -2, and so does one whose mark was taken off (tries.md, row 45).
            "up-remove-objects search-local object-data-group-flag > 0",
        ]
        for beach in beaches:
            actions += [*_at(beach), "up-remove-objects search-local object-data-distance g:< gl-ashore"]
        for other, (place, its) in enumerate(places):
            apart = math.dist(place, post)
            if other != number and apart <= high + max(low, ENEMY_NEAR):
                actions += [
                    *_at(place),
                    f"up-remove-objects search-local object-data-distance c:<= {max(low, its)}",
                    f"up-remove-objects search-local object-data-distance g:<= gl-busy-{other}",
                ]
        actions += [*_at(post), "up-target-point gl-back-x action-move -1 -1"]
        # What a search found stays for the next rule.
        for start in range(0, len(actions), AT_ONCE):
            rules.rule(due, actions[start : start + AT_ONCE])
    rules.rule(due, [f"up-modify-goal {called} g:= gl-time"])
