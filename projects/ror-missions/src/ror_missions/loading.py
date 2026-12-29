"""Lets a transport leave only with soldiers aboard (the person, 2026-12-29: "sends empty transports").

Until then it sailed 40 seconds after the order to board, whoever had got in. Now those aboard are counted: who was
picked and no longer stands on land. With fewer than half a ship it waits, and they are told again. After three such
waits it stays, those on land go home, and whoever is aboard sails with the next ones.

The count takes it that a search does not find who is aboard, or finds him where the ship is. Nobody has seen it in
the game yet (tries.md).
"""

from ror_missions.our_scripts import Rules

WAITS, AGAIN = 3, 30  # So often the order to board is given again, and so many seconds it has each time.
EMPTIED = 390
DESCENDING = "2"  # The order of a search from the farthest on. The game takes the number as it takes the name.
GOALS = {
    **{"gl-picked": 171, "gl-onshore": 175},  # Each four numbers that a search writes: the first is the count.
    **{"gl-ship-x": 59, "gl-ship-y": 60},
    **{"gl-aboard": 37, "gl-least": 38, "gl-tries": 42, "gl-kept": 90},
}
ON_FOOT = ("siege-weapon", "infantry", "archery", "cavalry", "cavalry-archer")
DUE = ["timer-triggered 6", "goal gl-landing-step 3", "up-compare-goal gl-time g:>= gl-landing-at"]


def the_ship(place: str, order: str = "search-order-asc") -> list[str]:
    """Return the actions that leave one transport in the list: the nearest to a place, or the farthest from it."""
    return [
        "up-full-reset-search",
        "up-find-local c: transport-ship-class c: 10",
        f"up-set-target-point {place}",
        f"up-clean-search search-local object-data-distance {order}",
        "up-remove-objects search-local object-data-index c:>= 1",
    ]


def _board_again() -> list[str]:
    """Return the actions that give the order to board once more."""
    return [
        *the_ship("gl-harbour-x"),
        "up-set-target-object search-local c: 0",
        "up-reset-search 1 1 0 0",
        "up-set-group search-local c: landing",
        "up-target-objects 1 action-garrison -1 -1",
    ]


def _emptied() -> str:
    """Return the rules that send the ship home as soon as all who were aboard stand by the goal of the landing."""
    rules = Rules()  # `gl-emptied` has its number from the rules of loading, which stand before these.
    at_beach = [
        "timer-triggered 6",
        "goal gl-landing-step 4",
        "goal gl-emptied 0",
        "up-compare-goal gl-time g:< gl-landing-at",
    ]
    ashore = [
        *the_ship("gl-harbour-x", DESCENDING),
        "up-set-target-object search-local c: 0",
        "up-get-point position-object gl-ship-x",
        "up-reset-search 1 1 0 0",
    ]
    ashore += [f"up-find-local c: {kind}-class c: 40" for kind in ON_FOOT]
    ashore += ["up-remove-objects search-local object-data-group-flag != landing"]
    ashore += ["up-set-target-point gl-ship-x", "up-remove-objects search-local object-data-distance c:<= 1"]
    ashore += [
        "up-set-target-point gl-inland-x",
        "up-remove-objects search-local object-data-distance c:> landed-reach",
    ]
    count = [f"up-find-local c: {kind}-class c: 40" for kind in ON_FOOT]
    first = ashore.index(count[-1]) + 1  # In two rules, or one is longer than the game takes.
    rules.rule(at_beach, ashore[:first])
    rules.rule(at_beach, [*ashore[first:], "up-get-search-state gl-onshore"])
    home = [*the_ship("gl-harbour-x", DESCENDING), "up-target-point gl-harbour-x action-move -1 -1"]
    rules.rule(
        [*at_beach, "up-compare-goal gl-aboard > 0", "up-compare-goal gl-onshore g:>= gl-aboard"],
        ["set-goal gl-emptied 1", *home],
    )
    return "\n".join(rules.lines) + "\n\n"


def _departure() -> str:
    """Return the rules that stand where the ship left, whoever was aboard."""
    rules = Rules()
    count = [*the_ship("gl-harbour-x"), "up-set-target-object search-local c: 0"]
    count += ["up-get-point position-object gl-ship-x", "up-reset-search 1 1 0 0"]
    count += [f"up-find-local c: {kind}-class c: 40" for kind in ON_FOOT]
    count += ["up-remove-objects search-local object-data-group-flag != landing"]
    count += ["up-set-target-point gl-ship-x", "up-remove-objects search-local object-data-distance c:<= 1"]
    rules.rule(DUE, count)
    rules.rule(
        DUE,
        [
            "up-get-search-state gl-onshore",
            "up-modify-goal gl-aboard g:= gl-picked",
            "up-modify-goal gl-aboard g:- gl-onshore",
            # Half a ship, or all who were picked where those are fewer. Never nobody.
            "up-modify-goal gl-least g:= gl-landing-size",
            "up-modify-goal gl-least c:+ 1",
            "up-modify-goal gl-least c:/ 2",
            "up-modify-goal gl-least g:min gl-picked",
            "up-modify-goal gl-least c:max 1",
            "up-modify-goal gl-aboard g:+ gl-kept",
        ],
    )
    sails = ["set-goal gl-landing-step 4", "set-goal gl-ashore landing-inland", "set-goal gl-tries 0"]
    sails += ["set-goal gl-kept 0", "set-goal gl-emptied 0", "up-modify-goal gl-landing-at c:+ landing-sails"]
    sails += [*the_ship("gl-harbour-x"), "up-target-point gl-beach-x action-unload -1 -1"]
    rules.rule([*DUE, "up-compare-goal gl-aboard g:>= gl-least"], sails)
    later = ["up-modify-goal gl-landing-at g:= gl-time"]
    again = ["up-modify-goal gl-tries c:+ 1", *later, f"up-modify-goal gl-landing-at c:+ {AGAIN}", *_board_again()]
    rules.rule([*DUE, f"up-compare-goal gl-tries < {WAITS}"], again)
    stays = ["set-goal gl-landing-step 0", "set-goal gl-tries 0", "up-modify-goal gl-kept g:= gl-aboard", *later]
    stays += ["up-modify-goal gl-landing-at g:+ gl-landing-pause"]
    stays += ["up-full-reset-search", "up-set-group search-local c: landing", "up-modify-group-flag 0 c: landing"]
    rules.rule(DUE, stays)
    return "\n".join(rules.lines) + "\n\n"


def loaded(part: str) -> str:
    """Write the rules of loading into the script of a landing, at the marks of `general/landing.per`."""
    rules = Rules()
    for name, goal in GOALS.items():
        rules.constant(name, goal)
    first = ["set-goal gl-tries 0", "set-goal gl-kept 0", "set-goal gl-aboard 0", "set-goal gl-least 0"]
    rules.constant("gl-emptied", EMPTIED)
    rules.rule(["true"], [*first, "set-goal gl-emptied 0", "set-goal gl-onshore 0", "disable-self"])
    # A ship that was sunk took whoever was aboard with it.
    rules.rule(
        ["timer-triggered 6", "up-compare-goal gl-kept > 0", "unit-type-count-total 545 < 1"], ["set-goal gl-kept 0"]
    )
    marks = {
        "; loading\n": "\n".join(rules.lines) + "\n\n",
        "; departure\n": _emptied() + _departure(),
        "    ; the-ship-to-board\n": "".join(f"    ({each})\n" for each in the_ship("gl-harbour-x")),
        "    ; picked\n": "    (up-get-search-state gl-picked)\n",
        # The one that is on the way is the farthest from the harbour. A second transport stays.
        "    ; the-ship-at-sea\n": "".join(f"    ({each})\n" for each in the_ship("gl-harbour-x", DESCENDING)),
    }
    for mark, text in marks.items():
        if not (times := part.count(mark)):
            raise ValueError(f"The script of a landing has no `{mark.strip()}`.")
        part = part.replace(mark, text, times)
    return part
