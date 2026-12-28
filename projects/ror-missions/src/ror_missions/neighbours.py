"""Lets the posts of an opponent call each other, without a group.

The distance to which a computer player helps (`sn-enemy-sighted-response-distance`) did not move men who stand guard:
in the Canyon of Death nobody came on Hard (seen on 2026-12-28). So when an enemy stands at a post, the script orders
whoever does nothing within reach to the place where it saw him, once until the post has had peace.

guards_home.py gives a man to the post nearest to him, so a helper would stay where he helped. So once it is quiet, a
post with more men than at the start sends as many back as a post in reach is short. They need not be the same men.
"""

import math
from dataclasses import dataclass

from ror_missions.cursor import UnreadableError
from ror_missions.guards_home import CLASSES, NO_SOLDIER, THERE, Post, home_posts
from ror_missions.names import object_name
from ror_missions.originals import Player
from ror_missions.our_scripts import Rules
from ror_missions.settings import Calls

NEAR = 10  # Tiles. An enemy so near to a post fights it.
QUIET = 30  # Seconds without him, after which an alarm is over.
AT_ONCE = 12  # Actions of one rule. A very long rule gives an error.
MOST_POSTS = 24
# From each of these numbers on one goal for each post: an alarm, when he was last seen, and the men at the start.
ALARM, HEARD, HAS = 413, 437, 461
CALL, POST, SHORT, SPARE, GAVE, STILL = 485, 487, 489, 490, 491, 492


@dataclass(frozen=True)
class _Calls:
    """The posts of one opponent, and what holds for all their calls."""

    posts: list[Post]
    kept: set[int]  # Whose men never leave.
    reach: int
    only: list[str]  # The fact of the level on which they call, when only on one.


def calling(plan: Calls, player: Player, levels: dict[str, str]) -> str:
    """Return the rules of the calls of one opponent. They need `gl-time`. `levels` holds the fact of each level."""
    posts = home_posts(player)
    if len(posts) > MOST_POSTS:
        raise UnreadableError(f"{player.name} has {len(posts)} posts, and only {MOST_POSTS} can call each other.")
    soldiers = [(int(each.x), int(each.y)) for each in player.objects if object_name(each.kind) not in NO_SOLDIER]
    manned = {number for number, post in enumerate(posts) if any(math.dist(each, post) <= THERE for each in soldiers)}
    keeps = plan.get("keeps", [])
    kept = {number for number, post in enumerate(posts) if any(math.dist(post, each) <= THERE for each in keeps)}
    calls = _Calls(posts, kept, plan["reach"], [levels[plan["on"]]] if "on" in plan else [])
    rules = Rules()
    names = {"gl-call-x": CALL, "gl-call-y": CALL + 1, "gl-post-x": POST, "gl-post-y": POST + 1}
    for name, number in {**names, "gl-short": SHORT, "gl-spare": SPARE, "gl-gave": GAVE, "gl-still": STILL}.items():
        rules.constant(name, number)
    for number, post in enumerate(posts):
        rules.constant(f"gl-alarm-{number}", ALARM + number)
        rules.constant(f"gl-heard-{number}", HEARD + number)
        rules.constant(f"gl-has-{number}", HAS + number)
        start = [f"set-goal gl-alarm-{number} 0", f"set-goal gl-heard-{number} 0"]
        rules.rule(["true"], [*start, "disable-self"])
        count = [*_around(post, THERE, "local"), "up-get-search-state gl-found"]
        rules.rule(["true"], [*count, f"up-modify-goal gl-has-{number} g:= gl-found", "disable-self"])
    for number, post in enumerate(posts):
        _look(rules, number, post, calls.only)
        _call(rules, number, calls)
    rules.rule(["true"], ["set-goal gl-gave 0", "set-goal gl-short 0", "set-goal gl-spare 0"])
    for giver, post in enumerate(posts):
        for taker in sorted(manned - kept - {giver}):
            if math.dist(post, posts[taker]) <= calls.reach:
                _back(rules, giver, taker, calls)
    return "\n".join(rules.lines).strip("\n")


def _around(post: Post, far: int, find: str) -> list[str]:
    """Search around a post."""
    return [
        "up-full-reset-search",
        f"set-goal gl-post-x {post[0]}",
        f"set-goal gl-post-y {post[1]}",
        "up-set-target-point gl-post-x",
        f"up-filter-distance c: -1 c: {far}",
        *(f"up-find-{find} c: {kind} c: 40" for kind in CLASSES),
    ]


def _idle() -> list[str]:
    """Leave out who does something, and who is in a wave."""
    return [
        "up-remove-objects search-local object-data-action != -1",
        "up-remove-objects search-local object-data-group-flag != -2",
    ]


def _look(rules: Rules, number: int, post: Post, only: list[str]) -> None:
    rules.rule([*only, "true"], [*_around(post, NEAR, "remote"), "up-get-search-state gl-found"])
    rules.rule([*only, "up-compare-goal gl-found-others > 0"], [f"up-modify-goal gl-heard-{number} g:= gl-time"])
    rules.rule(
        [*only, "true"], ["up-modify-goal gl-still g:= gl-time", f"up-modify-goal gl-still g:- gl-heard-{number}"]
    )
    rules.rule([*only, f"up-compare-goal gl-still c:>= {QUIET}"], [f"set-goal gl-alarm-{number} 0"])


def _call(rules: Rules, number: int, calls: _Calls) -> None:
    """Order whoever is idle within reach to the enemy at this post."""
    post = calls.posts[number]
    due = [*calls.only, f"goal gl-alarm-{number} 0", "up-compare-goal gl-found-others > 0"]
    seen = "up-set-target-object search-remote c: 0"
    rules.rule([*due, seen], ["up-get-point position-object gl-call-x"])
    actions = [*_around(post, calls.reach, "local"), *_idle()]
    for stays in sorted(calls.kept - {number}):
        place = calls.posts[stays]
        if math.dist(place, post) <= calls.reach + THERE:
            actions += [
                f"set-goal gl-post-x {place[0]}",
                f"set-goal gl-post-y {place[1]}",
                "up-set-target-point gl-post-x",
                f"up-remove-objects search-local object-data-distance c:<= {THERE}",
            ]
    actions += ["up-target-point gl-call-x action-attack-move -1 -1", f"set-goal gl-alarm-{number} 1"]
    # What a search found stays for the next rule.
    for start in range(0, len(actions), AT_ONCE):
        rules.rule(due, actions[start : start + AT_ONCE])


def _back(rules: Rules, giver: int, taker: int, calls: _Calls) -> None:
    """Send from a post with more men than at the start as many as another is short. One such order in each pass."""
    post, place = calls.posts[giver], calls.posts[taker]
    calm = [*calls.only, "goal gl-gave 0", f"goal gl-alarm-{giver} 0", f"goal gl-alarm-{taker} 0"]
    rules.rule(
        calm,
        [
            *_around(place, THERE, "local"),
            "up-get-search-state gl-found",
            f"up-modify-goal gl-short g:= gl-has-{taker}",
            "up-modify-goal gl-short g:- gl-found",
        ],
    )
    short = [*calm, "up-compare-goal gl-short > 0"]
    rules.rule(
        short,
        [
            *_around(post, THERE, "local"),
            *_idle(),
            "up-get-search-state gl-found",
            "up-modify-goal gl-spare g:= gl-found",
            f"up-modify-goal gl-spare g:- gl-has-{giver}",
        ],
    )
    rules.rule(
        [*short, "up-compare-goal gl-spare > 0"],
        [
            "up-modify-goal gl-spare g:min gl-short",
            "up-remove-objects search-local object-data-index g:>= gl-spare",
            f"set-goal gl-post-x {place[0]}",
            f"set-goal gl-post-y {place[1]}",
            "up-set-target-point gl-post-x",
            "up-target-point gl-post-x action-move -1 -1",
            "set-goal gl-gave 1",
        ],
    )
