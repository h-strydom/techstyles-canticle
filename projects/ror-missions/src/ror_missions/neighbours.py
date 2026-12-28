"""Lets the posts of an opponent call each other.

The distance to which a computer player helps (`sn-enemy-sighted-response-distance`) did not move men who stand guard:
in the Canyon of Death nobody came on Hard (seen on 2026-12-28). So when an enemy stands at a post, the script orders
whoever does nothing within reach to the place where it saw him, once until the post has had peace.

guards_home.py gives a man to the post nearest to him, and leaves alone who has the number of a group. So where the
helpers shall go home again, every man who may be called gets at the start the number of his post. Once all posts have
had peace, each idle man with a number goes back to his post. Nobody is counted, so losses change nothing.

A game has 20 numbers, and the waves, the voyages and the errands take those below 7. Where more posts need one, two
posts that are far apart share it, and a man of theirs goes back only to the one near him.
"""

import math
from dataclasses import dataclass
from itertools import combinations

from ror_missions.cursor import UnreadableError
from ror_missions.guards_home import CLASSES, NO_SOLDIER, THERE, Post, home_posts
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.our_scripts import Rules
from ror_missions.reach import CLOSED, Ground, pieces
from ror_missions.settings import Calls

NEAR = 10  # Tiles. An enemy so near to a post fights it.
QUIET = 30  # Seconds without him, after which an alarm is over.
AT_ONCE = 14  # Actions of one rule. A very long rule gives an error.
MOST_POSTS = 24
FIRST, LAST = 7, 19  # The numbers of groups that are free for posts.
# From each of these numbers on one goal for each post: an alarm, and when it is over.
ALARM, OVER = 413, 437
CALL, POST, STEP, SINCE, STILL, GO = 461, 463, 465, 466, 467, 468

type Spot = tuple[float, float]


@dataclass(frozen=True)
class _Calls:
    """The posts of one opponent, and what holds for all their calls."""

    posts: list[Post]
    men: list[list[Spot]]  # Where the soldiers of each post stand, each with the post nearest to him.
    helpers: dict[int, list[int]]  # For a post, the other posts whose men may come to it.
    never: dict[int, list[int]]  # For a post, those whose men never do: they are kept, or on other land.
    numbers: dict[int, int]  # The number of each post whose men get one.
    half: dict[int, int]  # For a post that shares its number, how near to it its own men are looked for.
    reach: int
    only: list[str]  # The fact of the level on which they call, when only on one.


def calling(plan: Calls, original: Original, player: Player, levels: dict[str, str]) -> str:
    """Return the rules of the calls of one opponent. They need `gl-time`. `levels` holds the fact of each level."""
    calls = _read(plan, original, player, [levels[plan["on"]]] if "on" in plan else [])
    rules = Rules()
    names = {"gl-call-x": CALL, "gl-call-y": CALL + 1, "gl-post-x": POST, "gl-post-y": POST + 1}
    for name, goal in {**names, "gl-step": STEP, "gl-since": SINCE, "gl-still": STILL, "gl-go": GO}.items():
        rules.constant(name, goal)
    for number in calls.helpers:
        rules.constant(f"gl-alarm-{number}", ALARM + number)
        rules.constant(f"gl-over-{number}", OVER + number)
        rules.rule(["true"], [f"set-goal gl-alarm-{number} 0", f"set-goal gl-over-{number} 0", "disable-self"])
    marked = _mark(rules, calls) if calls.numbers else []
    for number in calls.helpers:
        _look(rules, number, calls)
        _call(rules, number, calls, marked)
    if calls.numbers:
        _home(rules, calls, marked)
    return "\n".join(rules.lines).strip("\n")


def _read(plan: Calls, original: Original, player: Player, only: list[str]) -> _Calls:
    posts = home_posts(player)
    if len(posts) > MOST_POSTS:
        raise UnreadableError(f"{player.name} has {len(posts)} posts, and only {MOST_POSTS} can call each other.")
    men: list[list[Spot]] = [[] for _ in posts]
    for thing in player.objects:
        if object_name(thing.kind) not in NO_SOLDIER:
            nearest = min(range(len(posts)), key=lambda number: math.dist((thing.x, thing.y), posts[number]))
            men[nearest].append((thing.x, thing.y))
    land = _land(original, posts)
    keeps = plan.get("keeps", [])
    kept = {number for number, post in enumerate(posts) if any(math.dist(post, each) <= THERE for each in keeps)}
    helpers, never = dict[int, list[int]](), dict[int, list[int]]()
    for number, post in enumerate(posts):
        others = [other for other in range(len(posts)) if other != number]
        never[number] = [other for other in others if other in kept or land[other] != land[number]]
        near = [other for other in others if math.dist(post, posts[other]) <= plan["reach"]]
        if found := [other for other in near if other not in never[number]]:
            helpers[number] = found
    goes_home = plan.get("returns", False)
    called = sorted({other for each in helpers.values() for other in each if men[other]}) if goes_home else []
    numbers, half = _numbers(posts, called, plan["reach"] + NEAR)
    return _Calls(posts, men, helpers, never, numbers, half, plan["reach"], only)


def _land(original: Original, posts: list[Post]) -> list[int]:
    """Give the piece of land of each post. What players built does not part them, because soldiers break it."""
    things = [(thing.kind, thing.x, thing.y) for thing in original.neutral]
    land = pieces(Ground("original", original.width, original.terrain, things), "foot")
    width = original.width
    open_tiles = [place for place, piece in enumerate(land) if piece != CLOSED]
    return [land[min(open_tiles, key=lambda place: math.dist((place % width, place // width), post))] for post in posts]


def _numbers(posts: list[Post], marked: list[int], far: int) -> tuple[dict[int, int], dict[int, int]]:
    """Deal a number to each post. When there are too few, those farthest apart share one.

    A man of a shared number is looked for only within half the way between its two posts, and that must be farther than
    any man goes to help.
    """
    free = LAST - FIRST + 1
    shared, half = dict[int, int](), dict[int, int]()
    pairs = sorted(combinations(marked, 2), key=lambda pair: -math.dist(posts[pair[0]], posts[pair[1]]))
    for one, other in pairs:
        if len(marked) - len(shared) <= free:
            break
        apart = int(math.dist(posts[one], posts[other]) / 2)
        if apart >= far and not {one, other} & (shared.keys() | set(shared.values())):
            shared[other] = one
            half |= {one: apart, other: apart}
    if len(marked) - len(shared) > free:
        raise UnreadableError(f"{len(marked)} posts need a number of their own, and only {free} are free.")
    own = [number for number in marked if number not in shared]
    numbers = {number: FIRST + place for place, number in enumerate(own)}
    return numbers | {second: numbers[first] for second, first in shared.items()}, half


def _turns(calls: _Calls) -> list[list[int]]:
    """Put the posts in the order in which their men get their numbers.

    The search around a post goes as far as its farthest man, and may hold a man of a neighbour. So the neighbour goes
    first, and who has a number is left out. Two posts that share a number never go in one turn, because a group is made
    only once in a pass.
    """
    holds = dict[int, set[int]]()
    for number in calls.numbers:
        holds[number] = set()
        far = _far(calls, number) + 1  # One more, for a game that cuts a distance to a whole number.
        for other, spots in enumerate(calls.men):
            if other != number and any(math.dist(spot, calls.posts[number]) < far for spot in spots):
                if other not in calls.numbers:
                    raise UnreadableError(f"A man of post {calls.posts[other]} stands in post {calls.posts[number]}.")
                holds[number].add(other)
    turns, done = list[list[int]](), set[int]()
    while len(done) < len(holds):
        turn, taken = list[int](), set[int]()
        for number in sorted(holds.keys() - done):
            if holds[number] <= done and calls.numbers[number] not in taken:
                turn.append(number)
                taken.add(calls.numbers[number])
        if not turn:
            raise UnreadableError("Men of two posts stand in each other's post, so neither can go first.")
        turns.append(turn)
        done |= set(turn)
    return turns


def _far(calls: _Calls, number: int) -> int:
    """Give the tiles from a post to its farthest man."""
    return max(1, math.ceil(max(math.dist(spot, calls.posts[number]) for spot in calls.men[number])))


def _mark(rules: Rules, calls: _Calls) -> list[str]:
    """Give every man who may be called the number of his post. Return the fact that says it is done."""
    turns = _turns(calls)
    rules.rule([*calls.only, "true"], ["set-goal gl-step 0", "disable-self"])
    # The game counts a group only when the script runs again, so its number is given a pass later. The last turn
    # stands first, so that one pass takes one step.
    for step in range(len(turns), -1, -1):
        due = [*calls.only, f"goal gl-step {step}"]
        actions = [f"up-modify-group-flag 1 c: {calls.numbers[number]}" for number in turns[step - 1]] if step else []
        for number in turns[step] if step < len(turns) else []:
            actions += [
                *_around(calls.posts[number], _far(calls, number), "local"),
                "up-remove-objects search-local object-data-group-flag != -2",
                f"up-create-group 0 0 c: {calls.numbers[number]}",
            ]
        _rules(rules, due, [*actions, f"set-goal gl-step {step + 1}"])
    return [f"goal gl-step {len(turns) + 1}"]


def _rules(rules: Rules, facts: list[str], actions: list[str]) -> None:
    """Write as many rules as these actions need. What a search found stays for the next rule."""
    for start in range(0, len(actions), AT_ONCE):
        rules.rule(facts, actions[start : start + AT_ONCE])


def _at(post: Post) -> list[str]:
    return [f"set-goal gl-post-x {post[0]}", f"set-goal gl-post-y {post[1]}", "up-set-target-point gl-post-x"]


def _around(post: Post, far: int, find: str) -> list[str]:
    """Search around a post."""
    return [
        "up-full-reset-search",
        *_at(post),
        f"up-filter-distance c: -1 c: {far}",
        *(f"up-find-{find} c: {kind} c: 40" for kind in CLASSES),
    ]


def _look(rules: Rules, number: int, calls: _Calls) -> None:
    only, over = calls.only, f"gl-over-{number}"
    search = [*_around(calls.posts[number], NEAR, "remote"), "up-get-search-state gl-found"]
    rules.rule([*only, "true"], search)
    seen = [f"up-modify-goal {over} g:= gl-time", f"up-modify-goal {over} c:+ {QUIET}"]
    if calls.numbers:
        seen.append("up-modify-goal gl-since g:= gl-time")
    rules.rule([*only, "up-compare-goal gl-found-others > 0"], seen)
    rules.rule([*only, f"up-compare-goal gl-time g:>= {over}"], [f"set-goal gl-alarm-{number} 0"])


def _call(rules: Rules, number: int, calls: _Calls, marked: list[str]) -> None:
    """Order whoever is idle within reach to the enemy at this post."""
    due = [*calls.only, *marked, f"goal gl-alarm-{number} 0", "up-compare-goal gl-found-others > 0"]
    rules.rule([*due, "up-set-target-object search-remote c: 0"], ["up-get-point position-object gl-call-x"])
    actions = [
        *_around(calls.posts[number], calls.reach, "local"),
        "up-remove-objects search-local object-data-action != -1",
        # With numbers, only who has one of ours can find home again. Without, whoever is in a wave stays out.
        f"up-remove-objects search-local object-data-group-flag {f'c:< {FIRST}' if calls.numbers else '!= -2'}",
    ]
    for other in calls.never[number]:
        if math.dist(calls.posts[other], calls.posts[number]) <= calls.reach + THERE:
            actions += [*_at(calls.posts[other]), f"up-remove-objects search-local object-data-distance c:<= {THERE}"]
    actions += ["up-target-point gl-call-x action-attack-move -1 -1", f"set-goal gl-alarm-{number} 1"]
    _rules(rules, due, actions)


def _home(rules: Rules, calls: _Calls, marked: list[str]) -> None:
    """Once all posts have had peace, send whoever does nothing away from his post back to it."""
    rules.rule(["true"], ["set-goal gl-since 0", "disable-self"])
    rules.rule(["true"], ["set-goal gl-go 0", "up-modify-goal gl-still g:= gl-time"])
    rules.rule(["true"], ["up-modify-goal gl-still g:- gl-since"])
    quiet = [*calls.only, *marked, f"up-compare-goal gl-still c:>= {QUIET}"]
    rules.rule(quiet, ["set-goal gl-go 1", "up-modify-goal gl-since g:= gl-time"])
    for number, group in calls.numbers.items():
        actions = [
            "up-full-reset-search",
            *_at(calls.posts[number]),
            *(f"up-find-local c: {kind} c: 240" for kind in CLASSES),
            f"up-remove-objects search-local object-data-group-flag != {group}",
            "up-remove-objects search-local object-data-action != -1",
            f"up-remove-objects search-local object-data-distance c:< {THERE}",  # He stands at it.
        ]
        if number in calls.half:
            actions.append(f"up-remove-objects search-local object-data-distance c:> {calls.half[number]}")
        _rules(rules, [*calls.only, "goal gl-go 1"], [*actions, "up-target-point gl-post-x action-move -1 -1"])
