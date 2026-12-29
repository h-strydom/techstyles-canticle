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
from typing import NamedTuple

from ror_missions.built_later import AT_ONCE, CLASSES, ENEMY_NEAR, SLINGERS, Known, built_later
from ror_missions.camps import BUILDINGS, CAPTURED, SCENERY, WALLS
from ror_missions.conversion import left_out
from ror_missions.names import object_name
from ror_missions.originals import Player
from ror_missions.our_scripts import Rules
from ror_missions.rally import FAR, Door
from ror_missions.shores import WARSHIPS

AFTER = 25  # Seconds with no enemy near a post, and between two orders to go back.
THERE = 10  # Tiles. Who is so near to a post stands at it, and places so near to each other are one post.
RING = 3  # Tiles. No post calls a man who has another one so much nearer.
STRAYED = 30  # Tiles. Who is farther from a post than this, or than he goes to help, is not called back to it.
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
DOOR_AT = 280  # The next second at which the doors are cleared, and what a look found at one of them.
QUIET = 297

type Post = tuple[int, int]


class AtHome(NamedTuple):
    """What the rules know of those whom he trains: their places, the doors, and who guards a door from the start."""

    gathers: Sequence[tuple[Post, int]] = ()  # Each place with the tiles within which a man stands at it.
    doors: Sequence[Door] = ()
    guards: Sequence[Post] = ()
    stays: bool = False  # Whether he has marked guards, whom a thing may keep from the calls (sentries.py).
    slingers: bool = False


NOBODY_HOME = AtHome()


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


def going_home(places: Sequence[Post], helps: int, beaches: Sequence[Post] = (), at_home: AtHome = NOBODY_HOME) -> str:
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
        _call(rules, number, _with_radius(places, at_home.gathers), max(STRAYED, helps), _seek(at_home, beaches))
    _clear_doors(rules, at_home, _with_radius(places, at_home.gathers), beaches)
    built_later(rules, Known(at_home.gathers, at_home.doors, at_home.guards, beaches, at_home.stays, _own(at_home)))
    return "\n".join(rules.lines).strip("\n")


def _left_to_their_thing(stays: bool) -> list[str]:
    """Return what leaves out the guards who stay with what they guard. Without marked guards it costs no rule."""
    return ["up-remove-objects search-local object-data-group-flag g:== gl-stay-mark"] if stays else []


def _own(at_home: AtHome) -> tuple[str | int, ...]:
    return (*CLASSES, SLINGERS) if at_home.slingers else CLASSES


def _seek(at_home: AtHome, beaches: Sequence[Post]) -> tuple[list[str], list[str]]:
    """Give what a call looks for, and what it leaves out again."""
    skips = _left_to_their_thing(at_home.stays)
    for beach in beaches:
        skips += [*_at(beach), "up-remove-objects search-local object-data-distance g:< gl-ashore"]
    return [f"up-find-local c: {kind} c: 40" for kind in _own(at_home)], skips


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


def _clear_doors(rules: Rules, at_home: AtHome, posts: Sequence[tuple[Post, int]], beaches: Sequence[Post]) -> None:
    """Send to its place whoever stands idle at the door of a building that trains (#4284).

    A man at a door never counts as there, also where a post of guards is near (seen on the Acropolis). Who started at
    the door to guard it stays, known by the tile that he started on. Nobody is sent while an enemy is near the door,
    and not again for a while, so that nobody walks to and fro.
    """
    if not at_home.doors:
        return
    radii = dict(posts)
    for name, goal in {"gl-door-at": DOOR_AT, "gl-door-foe": DOOR_AT + 1}.items():
        rules.constant(name, goal)
    rules.rule(["true"], ["set-goal gl-door-at 0", "set-goal gl-door-foe 0", "disable-self"])
    due = "up-compare-goal gl-time g:>= gl-door-at"
    places = [post for post, _ in posts]
    for door in at_home.doors:
        calm = f"goal gl-busy-{places.index(door.place)} 0"  # Nor while an enemy is near the place.
        look = [
            "up-full-reset-search",
            *_at(door.spot),
            f"up-filter-distance c: -1 c: {ENEMY_NEAR}",
            *(f"up-find-remote c: {kind} c: 40" for kind in CLASSES),
            "up-get-search-state gl-found",
            "up-modify-goal gl-door-foe g:= gl-found-others",
        ]
        rules.rule([due], look)
        actions = [
            "up-full-reset-search",
            *_at(door.spot),
            f"up-filter-distance c: -1 c: {door.wide}",
            *(f"up-find-local c: {kind} c: 40" for kind in _own(at_home)),
            "up-remove-objects search-local object-data-action != -1",
            "up-remove-objects search-local object-data-group-flag > 0",
            *_left_to_their_thing(at_home.stays),
        ]
        for guard in at_home.guards:
            if math.dist(guard, door.spot) <= door.wide + 1:
                actions += [*_at(guard), "up-remove-objects search-local object-data-distance c:<= 1"]
        # Who already stands at the place, or right beside it, has arrived.
        actions += [
            *_at(door.place),
            f"up-remove-objects search-local object-data-distance c:<= {radii.get(door.place, THERE) + 1}",
        ]
        for beach in beaches:
            actions += [*_at(beach), "up-remove-objects search-local object-data-distance g:< gl-ashore"]
        actions += [*_at(door.place), "up-target-point gl-back-x action-move -1 -1"]
        for start in range(0, len(actions), AT_ONCE):
            rules.rule([due, "up-compare-goal gl-door-foe <= 0", calm], actions[start : start + AT_ONCE])
    rules.rule([due], ["up-modify-goal gl-door-at g:= gl-time", f"up-modify-goal gl-door-at c:+ {AFTER}"])


def _call(
    rules: Rules, number: int, places: Sequence[tuple[Post, int]], far: int, seek: tuple[Sequence[str], Sequence[str]]
) -> None:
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
            *seek[0],
            "up-remove-objects search-local object-data-action != -1",
            # Without a mark it reads -2, and so does one whose mark was taken off (tries.md, row 45).
            "up-remove-objects search-local object-data-group-flag > 0",
        ]
        actions += seek[1]
        for other, (place, its) in enumerate(places):
            apart = math.dist(place, post)
            if other != number and apart <= high + max(low, ENEMY_NEAR):
                actions += [
                    *_at(place),
                    # Two posts as near to him as each other would both leave him to the other: the earlier one wins.
                    f"up-remove-objects search-local object-data-distance c:<= {max(low - (other > number), its)}",
                    f"up-remove-objects search-local object-data-distance g:<= gl-busy-{other}",
                ]
        actions += [*_at(post), "up-target-point gl-back-x action-move -1 -1"]
        # What a search found stays for the next rule.
        for start in range(0, len(actions), AT_ONCE):
            rules.rule(due, actions[start : start + AT_ONCE])
    rules.rule(due, [f"up-modify-goal {called} g:= gl-time"])
