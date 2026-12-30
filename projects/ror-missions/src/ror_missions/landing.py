"""Writes the part of a script that lands soldiers from a transport, again and again.

Every opponent with `landing` in his settings has it. The game has not yet shown all of it (tries.md, "Landing").
"""

import math
from dataclasses import dataclass

from ror_missions.loading import SOON, loaded, the_ship, turn
from ror_missions.our_scripts import Rules, in_numbers, script
from ror_missions.shores import ASHORE, CLEAR, COAST
from ror_missions.two_shores import MARCHES, Shore, chosen, declare
from ror_missions.waves import CIRCLES_A_RULE, across

type Tile = tuple[int, int]
SHIP_REACH = 14  # Tiles from the water to what a ship there goes for. It saw your Town Center from so far.
SHIP_THERE = 10  # So near to its place a ship is there: it shoots from 6 to 7 tiles off what the place was chosen for.
WITH_THE_SHIP = 16  # Farther than this from the water off the beach, the warships stay with the transport.
SIEGE_WALKS = 0.6  # Tiles in a second of the game: a Stone Thrower, the slowest who boards.


@dataclass(frozen=True)
class Landing:
    """How somebody lands. All times are in seconds, and all distances in tiles."""

    beach: Tile
    goal: Tile  # Where those who are ashore fight their way to.
    first: int
    pause: int
    size: int = 5  # A Light Transport of Return of Rome holds no more.
    siege: int = 0  # So many of them are siege weapons.
    boards: int = 40  # So long they may take to go aboard,
    sails: int = 120  # and so long the ship to sail and to unload.
    near: int = 30  # Only those who are so near to the ship go aboard.
    inland: int = ASHORE  # Whoever is so near to the beach is ashore.
    spare: Tile | None = None  # Where it goes when the person has built on the beach.
    escort: bool = False  # The warships go with the ship.
    stays_with: bool = True  # They go where it is until it is near the beach, as they are faster.
    harbour: Tile | None = None  # Water where the ship waits for its passengers, when not where it is built.
    waits: tuple[int, ...] = ()  # The numbers of the triggers that must all have come before the first landing.
    off: tuple[tuple[int, int, int], ...] = ()  # Circles over what cannot be reached on foot from the beach.
    ships_only: bool = False  # Nothing of his stands near the goal at the start, and only a ship brings him there.
    waiting: tuple[Tile, ...] = ()  # The water where ships of his wait: off the beach, and off the spare one.
    looks: tuple[Tile, ...] = ()  # Where the landed look around when they see nothing of the person.
    firing: tuple[Tile, ...] = ()  # Water from which the escort goes for what it knows of the person.
    other: Shore | None = None  # A second land, when the person may be on either (two_shores.py).
    brisk: bool = True  # What waits for the ship looks every 5 seconds (loading.py).
    aside: Tile | None = None  # Water beside where they board, where the escort waits for them.


def by_level() -> str:
    """Return the rule of a mission: its times and its size are those of the level, which goals hold."""
    rules = Rules()
    rules.rule(
        ["true"],
        [
            "up-modify-goal gl-landing-at g:= gl-landing-starts",
            "up-modify-goal gl-landing-pause g:= gl-landing-rests",
            "up-modify-goal gl-landing-size g:= gl-landing-holds",
            "disable-self",
        ],
    )
    return in_numbers("\n".join(rules.lines))


def by_sea(plan: Landing) -> str:
    """Return the part of the script. It stands behind the first part, which counts the time."""
    rules = Rules()
    for name, value in {
        **{"landing-first": plan.first, "landing-pause": plan.pause, "landing-size": plan.size},
        **{"landing-siege": plan.siege, "landing-boards": plan.boards, "landing-sails": plan.sails},
        **{"landing-shooters": plan.siege + (plan.size + 2) // 3},
        **{"landing-near": plan.near, "landing-inland": plan.inland, "landed-reach": reach(plan)},
        **{"gl-beach-x": 105, "gl-beach-y": 106, "gl-inland-x": 109, "gl-inland-y": 110},
        **{"gl-water-x": 230, "gl-water-y": 231},
    }.items():
        rules.constant(name, value)
    names = ("gl-beach-x", "gl-beach-y", "gl-inland-x", "gl-inland-y", "gl-water-x", "gl-water-y")
    places = dict(zip(names, (*plan.beach, *plan.goal, *_waits_at(plan)), strict=True))
    rules.rule(["true"], [*(f"set-goal {name} {value}" for name, value in places.items()), "disable-self"])
    if plan.other:
        declare(rules)
    sieged = _siege(plan, _errand(plan, script("general/landing")))
    part = loaded(sieged, brisk=plan.brisk, aside=plan.aside)
    part = _into(part, "    ; errand-near\n", _near_the_goal() if plan.other else "")
    other = (plan.other.looks or (plan.other.goal,)) if plan.other else ()
    part = _into(part, "; round\n", _round(plan.looks or (plan.goal,), other))
    part = _into(part, "; stragglers\n", _stragglers(brisk=plan.brisk) if plan.ships_only else "")
    if plan.harbour:
        part = _into(part, "; guards-stay\n", _harbour(plan.harbour) + "; guards-stay\n")
        # The map says where it is. Where the ship happens to lie, on her way home, nobody is near to board.
    # In front of the rules that turn the timer.
    part = _into(
        part,
        "; escort\n",
        _escort(plan.firing, stays_with=plan.stays_with, brisk=plan.brisk) + _clears() if plan.escort else "",
    )
    # Where the landed are ordered on, a Slinger is one of them: he stayed on the beach. Not in the perfect missions.
    slingers = "    (up-find-local c: slinger-class c: 40)\n" if plan.brisk else ""
    part = part.replace("    ; slingers\n", slingers)
    if plan.other:  # In front of the rule that begins a voyage.
        part = _into(part, "; guards-stay\n", chosen((plan.beach, plan.goal), plan.other) + "; guards-stay\n")
    if plan.waits:
        part = _into(part, "    ; waits\n", "    (goal gl-landing-waits 0)\n")
        _wait_for(rules, plan.waits)
    spares = _spare(plan.spare, _waits_at(plan, -1), _on(plan, 0)) if plan.spare else ""
    if plan.other and plan.other.spare:
        spares += _spare(plan.other.spare, plan.other.spare, _on(plan, 1))
    return in_numbers("\n".join(rules.lines) + "\n\n" + part + spares + (turn() if plan.brisk else ""))


def _on(plan: Landing, side: int) -> list[str]:
    """Return the fact that the voyage goes to one land, where there are two."""
    return [f"goal gl-side {side}"] if plan.other else []


def _near_the_goal() -> str:
    """Return the actions that leave out of an errand who is on the land of an earlier voyage."""
    actions = ["up-set-target-point gl-inland-x", f"up-remove-objects search-local object-data-distance c:> {MARCHES}"]
    return "".join(f"    ({each})\n" for each in actions)


def _waits_at(plan: Landing, which: int = 0) -> Tile:
    """Give the water where his ships wait. A landing that names none has its beach for it."""
    return plan.waiting[which] if plan.waiting else plan.beach


def _into(part: str, mark: str, text: str) -> str:
    """Put a text where a mark stands, a line of its own in the script.

    Raises:
        ValueError: the script does not have the mark exactly once, so the text would be lost.
    """
    if part.count(mark) != 1:
        raise ValueError(f"The script of a landing has not exactly one `{mark.strip()}`.")
    return part.replace(mark, text)


def _errand(plan: Landing, part: str) -> str:
    """Drop from the targets of an errand, and from what is in reach, what lies across the water."""
    for mark, goal in (("; across\n", "goal gl-errand 3"), ("; across-reach\n", "goal gl-thrower-next 3")):
        rules = Rules()
        for side, off in enumerate((plan.off, *((plan.other.off,) if plan.other else ()))):
            for start in range(0, len(off), CIRCLES_A_RULE):
                rules.rule([goal, *_on(plan, side)], across(off[start : start + CIRCLES_A_RULE], "gl-errand-off"))
        part = _into(part, mark, "".join(f"{line}\n" for line in rules.lines))
    return part


def _siege(plan: Landing, part: str) -> str:
    """Let the ship wait longer when a siege weapon was picked: it may walk from as far as it was called."""
    picked, waits = "; siege-picked\n", "    (up-modify-goal gl-landing-at c:+ landing-boards)\n"
    if not plan.siege:
        return _into(_into(part, picked, ""), "; siege-start\n", "")
    start = Rules()
    start.constant("gl-boards-more", 224)
    start.rule(["true"], ["set-goal gl-boards-more 0", "disable-self"])
    part = _into(part, "; siege-start\n", "\n".join(start.lines) + "\n\n")
    rules = Rules()
    rules.rule(["goal gl-picking 1"], ["set-goal gl-boards-more 0", "up-get-search-state gl-found"])
    more = max(0, math.ceil(plan.near / SIEGE_WALKS) + 10 - plan.boards)
    rules.rule(["goal gl-picking 1", "up-compare-goal gl-found > 0"], [f"set-goal gl-boards-more {more}"])
    part = _into(part, picked, "\n".join(rules.lines) + "\n\n")
    return _into(part, waits, waits + "    (up-modify-goal gl-landing-at g:+ gl-boards-more)\n")


def reach(plan: Landing) -> int:
    """Give how far from the goal a passenger may be when the voyage is over: as far as the beach, and a little more."""
    lands = [(plan.goal, (plan.beach, plan.spare))]
    if other := plan.other:
        lands.append((other.goal, (other.beach, other.spare)))
    return max(math.ceil(math.dist(each, goal)) for goal, shores in lands for each in shores if each) + 8


def _stragglers(*, brisk: bool) -> str:
    """Return the rule that marks whoever is over there without the mark of a landing, whatever he missed it by."""
    rules = Rules()
    rules.rule(
        ["timer-triggered 6", "up-compare-goal gl-ashore > 0"],
        [
            "up-full-reset-search",
            *(f"up-find-local c: {kind}-class c: 40" for kind in ("siege-weapon", "infantry", "archery")),
            *(f"up-find-local c: {kind}-class c: 40" for kind in ("cavalry", "cavalry-archer")),
            *(["up-find-local c: slinger-class c: 40"] if brisk else []),
            "up-set-target-point gl-inland-x",
            "up-remove-objects search-local object-data-distance c:> landed-reach",
            "up-remove-objects search-local object-data-group-flag c:!= -2",  # Without a mark it reads -2.
            "up-create-group 0 0 c: landed",
            "set-goal gl-mark-landed 1",
        ],
    )
    return "\n".join(rules.lines) + "\n\n"


def _round(places: tuple[Tile, ...], other: tuple[Tile, ...] = ()) -> str:
    """Return the rules that name the place where the landed look, for an errand that found nobody."""
    rules = Rules()
    for name, value in {"gl-round": 229, "gl-round-until": 245, "gl-round-x": 246, "gl-round-y": 247}.items():
        rules.constant(name, value)
    lands = [places, *([other] if other else [])]
    count = max(map(len, lands))  # A shorter round goes again over its places.
    rules.constant("round-places", count)
    first = [f"set-goal gl-round {count - 1}", "set-goal gl-round-until 0"]
    rules.rule(
        ["true"], [*first, f"set-goal gl-round-x {places[0][0]}", f"set-goal gl-round-y {places[0][1]}", "disable-self"]
    )
    due = ["goal gl-errand 3", "up-compare-goal gl-time g:>= gl-round-until"]
    rules.rule(
        due,
        ["up-modify-goal gl-round c:+ 1", "up-modify-goal gl-round c:mod round-places"],
    )
    for side, land in enumerate(lands):
        for number in range(count):
            x, y = land[number % len(land)]
            when = [*due, f"goal gl-round {number}", *([f"goal gl-side {side}"] if other else [])]
            rules.rule(when, [f"set-goal gl-round-x {x}", f"set-goal gl-round-y {y}"])
    rules.rule(due, ["up-modify-goal gl-round-until g:= gl-time", "up-modify-goal gl-round-until c:+ 60"])
    return "\n".join(rules.lines) + "\n\n"


# A warship that is out with a wave stays with it.
AWAY = "up-remove-objects search-local object-data-group-flag == wave"


def _clears() -> str:
    """Return the rules that move a warship off the beach, once it lies there and nothing of the person is near."""
    rules = Rules()
    rules.constant("ship-in-the-way", CLEAR - 1)
    when = ["timer-triggered 6", "up-compare-goal gl-ashore > 0"]
    around = ["up-full-reset-search", "up-set-target-point gl-beach-x", "up-filter-distance c: -1 c: 10"]
    rules.rule(
        when,
        [
            *around,
            *(f"up-find-remote c: {kind}-class c: 1" for kind in ("building", "villager", "infantry", "archery")),
            *(f"up-find-remote c: {kind}-class c: 1" for kind in ("cavalry", "siege-weapon")),
            "up-get-search-state gl-found",
        ],
    )
    rules.rule(
        [*when, "up-compare-goal gl-found-others < 1"],
        [
            "up-full-reset-search",
            "up-set-target-point gl-beach-x",
            "up-filter-distance c: -1 c: ship-in-the-way",
            "up-find-local c: warship-class c: 10",
            AWAY,
            "up-remove-objects search-local object-data-action != -1",
            "up-target-point gl-water-x action-move -1 -1",
        ],
    )
    return "\n".join(rules.lines) + "\n\n"


def _wait_for(rules: Rules, numbers: tuple[int, ...]) -> None:
    """Count down the triggers that the landing waits for."""
    rules.constant("gl-landing-waits", 130)
    rules.rule(["true"], [f"set-goal gl-landing-waits {len(numbers)}", "disable-self"])
    for number in numbers:
        rules.rule([f"event-detected trigger {number}"], ["up-modify-goal gl-landing-waits c:- 1", "disable-self"])


def _harbour(tile: Tile) -> str:
    """Return the rule that sends the ship to where its passengers are, while it has none.

    It also holds after the minute of a landing has come, because a Dock and its ship can be built later than that.
    """
    rules = Rules()
    rules.constant("gl-harbour-y", 108)
    rules.rule(
        ["timer-triggered 6", "goal gl-landing-step 0"],
        [
            f"set-goal gl-harbour-x {tile[0]}",
            f"set-goal gl-harbour-y {tile[1]}",
            "up-full-reset-search",
            "up-find-local c: transport-ship-class c: 1",
            "up-target-point gl-harbour-x action-move -1 -1",
        ],
    )
    return "\n".join(rules.lines) + "\n\n"


def _escort(coast: tuple[Tile, ...], *, stays_with: bool, brisk: bool) -> str:
    """Return the rules that send the warships with the transport.

    They wait off the beach, never on it. Once something of the person is known within their reach from the water
    near the landing, they attack-move to the water nearest to it. Each place is ordered once, because an order that
    comes again pulls a ship from what it shoots, to and fro.
    """
    rules = Rules()
    for name, value in {
        **{"gl-aim": 232, "gl-aim-x": 233, "gl-aim-y": 234, "gl-sent-x": 235, "gl-sent-y": 236},
        **{"gl-dest-x": 237, "gl-dest-y": 238, "gl-aim-at-x": 239, "gl-aim-at-y": 240},
        **{"gl-aim-far": 241, "gl-aim-best": 242, "gl-aim-place-x": 243, "gl-aim-place-y": 244},
        **{"gl-aim-next": 248, "ship-there": SHIP_THERE},
        **{"ship-reach": SHIP_REACH, "ship-misses": SHIP_REACH + 1},
    }.items():
        rules.constant(name, value)
    first = ["set-goal gl-aim 0", "set-goal gl-sent-x -1", "set-goal gl-sent-y -1"]
    first += ["set-goal gl-dest-x -1", "set-goal gl-dest-y -1", "set-goal gl-aim-next 0"]
    rules.rule(["true"], [*first, "set-goal gl-aim-far 0", "set-goal gl-aim-best 0", "disable-self"])
    # Before the next voyage everything is forgotten, so that its escort is ordered anew.
    rules.rule(
        ["timer-triggered 6", "up-compare-goal gl-landing-step != 4"],
        ["set-goal gl-aim 0", "set-goal gl-sent-x -1"],
    )
    look = SOON if brisk else "timer-triggered 6"  # Beside the ship, and not where it was 20 seconds ago.
    sails = [look, "goal gl-landing-step 4", "up-compare-goal gl-time g:< gl-landing-at"]
    if coast:
        _aim_at(rules, sails, coast)
    rules.rule(
        [*sails, "goal gl-aim 0"],
        ["up-modify-goal gl-dest-x g:= gl-water-x", "up-modify-goal gl-dest-y g:= gl-water-y"],
    )
    rules.rule(
        [*sails, "goal gl-aim 1"],
        ["up-modify-goal gl-dest-x g:= gl-aim-x", "up-modify-goal gl-dest-y g:= gl-aim-y"],
    )
    if stays_with:
        _keep_with_the_ship(rules, sails)
    moved = "(up-compare-goal gl-dest-{0} g:!= gl-sent-{0})"
    rules.rule(
        [*sails, f"or {moved.format('x')} {moved.format('y')}"],
        [
            "up-full-reset-search",
            "up-find-local c: warship-class c: 10",
            AWAY,
            "up-target-point gl-dest-x action-attack-move -1 -1",
            "up-copy-point gl-sent-x gl-dest-x",
        ],
    )
    # A ship that was built since, or that has lain still elsewhere since, goes there too.
    rules.rule(
        sails,
        [
            "up-full-reset-search",
            "up-find-local c: warship-class c: 10",
            AWAY,
            "up-set-target-point gl-dest-x",
            "up-remove-objects search-local object-data-distance c:<= ship-there",
            "up-remove-objects search-local object-data-action != -1",
            "up-get-search-state gl-found",
        ],
    )
    rules.rule([*sails, "up-compare-goal gl-found > 0"], ["up-target-point gl-dest-x action-attack-move -1 -1"])
    return "\n".join(rules.lines) + "\n\n"


def _keep_with_the_ship(rules: Rules, sails: list[str]) -> None:
    """Have the warships go where the transport is until it is near the water off the beach.

    They are faster, and it came behind them alone (4344).
    """
    for name, goal in {"gl-escort-x": 482, "gl-escort-y": 483, "gl-escort-far": 492}.items():
        rules.constant(name, goal)
    rules.rule(["true"], ["set-goal gl-escort-far 0", "disable-self"])
    under_way = [*sails, "goal gl-emptied 0"]
    where = [*the_ship(), "up-set-target-object search-local c: 0"]
    where += ["up-get-point position-object gl-escort-x", "up-get-point-distance gl-escort-x gl-water-x gl-escort-far"]
    rules.rule(under_way, where)
    rules.rule(
        [*under_way, f"up-compare-goal gl-escort-far > {WITH_THE_SHIP}"],
        ["up-modify-goal gl-dest-x g:= gl-escort-x", "up-modify-goal gl-dest-y g:= gl-escort-y"],
    )


def _aim_at(rules: Rules, sails: list[str], coast: tuple[Tile, ...]) -> None:
    """Choose, once a voyage, the water nearest to what is known of the person near the beach.

    One thing is tried at each turn, the nearest to the beach first. While no water is within reach of it, the next
    turn tries the next one.
    """
    looking = [*sails, "goal gl-aim 0"]
    rules.rule(
        looking,
        [
            "up-full-reset-search",
            "up-set-target-point gl-beach-x",
            f"up-filter-distance c: -1 c: {COAST + SHIP_REACH}",
            *(f"up-find-remote c: {kind}-class c: 8" for kind in ("building", "villager", "infantry", "archery")),
            "up-find-remote c: cavalry-class c: 8",
            "up-clean-search search-remote object-data-distance search-order-asc",
            "up-get-search-state gl-found",
            "set-goal gl-aim-best ship-misses",
        ],
    )
    found = [*looking, "up-compare-goal gl-found-others > 0"]
    rules.rule([*found, "up-compare-goal gl-aim-next g:>= gl-found-others"], ["set-goal gl-aim-next 0"])
    rules.rule(
        [*found, "up-set-target-object search-remote g: gl-aim-next"], ["up-get-point position-object gl-aim-at-x"]
    )
    for x, y in coast:
        rules.rule(
            found,
            [
                f"set-goal gl-aim-place-x {x}",
                f"set-goal gl-aim-place-y {y}",
                "up-get-point-distance gl-aim-at-x gl-aim-place-x gl-aim-far",
            ],
        )
        rules.rule(
            [*found, "up-compare-goal gl-aim-far g:< gl-aim-best"],
            [
                "up-modify-goal gl-aim-best g:= gl-aim-far",
                "up-copy-point gl-aim-x gl-aim-place-x",
            ],
        )
    rules.rule([*found, "up-compare-goal gl-aim-best c:<= ship-reach"], ["set-goal gl-aim 1"])
    rules.rule(found, ["up-modify-goal gl-aim-next c:+ 1"])


def _spare(tile: Tile, water: Tile, side: list[str]) -> str:
    """Return the rules that move the landing to the second beach, when something of the person stands at the first."""
    rules = Rules()
    rules.rule(
        ["goal gl-landing-step 4", *side],
        [
            "up-full-reset-search",
            "up-set-target-point gl-beach-x",
            "up-filter-distance c: -1 c: 4",
            "up-find-remote c: building-class c: 1",
            "up-find-remote c: wall-class c: 1",
            "up-get-search-state gl-found",
        ],
    )
    rules.rule(
        ["goal gl-landing-step 4", "up-compare-goal gl-found-others > 0", *side],
        [
            *(f"set-goal gl-beach-x {tile[0]}", f"set-goal gl-beach-y {tile[1]}"),
            *(f"set-goal gl-water-x {water[0]}", f"set-goal gl-water-y {water[1]}"),
        ],
    )
    return "\n".join(rules.lines) + "\n"
