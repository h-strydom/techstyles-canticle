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
BY_THE_HARBOUR = 12  # A transport farther from it than this was left somewhere, in tiles.
_SHIPS = ("up-full-reset-search", "up-find-local c: transport-ship-class c: 10")
GOALS = {
    **{"gl-picked": 171, "gl-onshore": 175},  # Each four numbers that a search writes: the first is the count.
    **{"gl-ship-x": 59, "gl-ship-y": 60},
    **{"gl-aboard": 37, "gl-least": 38, "gl-tries": 42, "gl-kept": 90},
    **{"gl-ship-id": 499, "gl-harbour-kept": 500, "gl-ashore-before": 501, "gl-ship-seen": 502},
    **{"gl-living": 506},  # Both searches write four numbers.
}
ON_FOOT = ("siege-weapon", "infantry", "archery", "cavalry", "cavalry-archer")
DUE = ["timer-triggered 6", "goal gl-landing-step 3", "up-compare-goal gl-time g:>= gl-landing-at"]


def the_ship() -> list[str]:
    """Return the actions that leave the transport of the voyage in the list, and no other.

    It is kept by its number: a search by where it lies gave the orders at sea to a second ship of his. A ship that was
    sunk or converted is not found.
    """
    return [*_SHIPS, "up-remove-objects search-local object-data-id g:!= gl-ship-id"]


def _chosen() -> list[str]:
    """Return the actions that choose the ship at the harbour and keep its number."""
    return [
        *_SHIPS,
        "up-set-target-point gl-harbour-x",
        "up-clean-search search-local object-data-distance search-order-asc",
        "up-remove-objects search-local object-data-index c:>= 1",
        "up-set-target-object search-local c: 0",
        "up-get-object-data object-data-id gl-ship-id",
    ]


def _board_again() -> list[str]:
    """Return the actions that give the order to board once more."""
    return [
        *the_ship(),
        "up-set-target-object search-local c: 0",
        "up-reset-search 1 1 0 0",
        "up-set-group search-local c: landing",
        "up-target-objects 1 action-garrison -1 -1",
    ]


def _harbour_and_others() -> str:
    """Return the rules that keep where the harbour is, and bring every other transport home to it."""
    rules = Rules()
    found = ["timer-triggered 6", "goal gl-harbour-kept 0", "unit-type-count-total 545 >= 1"]
    where = [*_SHIPS, "up-set-target-object search-local c: 0", "up-get-point position-object gl-harbour-x"]
    rules.rule(found, [*where, "set-goal gl-harbour-kept 1"])
    far = ["up-set-target-point gl-harbour-x"]
    far += [f"up-remove-objects search-local object-data-distance c:<= {BY_THE_HARBOUR}"]
    far += ["up-target-point gl-harbour-x action-move -1 -1"]
    known = ["timer-triggered 6", "goal gl-harbour-kept 1"]
    rules.rule([*known, "up-compare-goal gl-landing-step != 4"], [*_SHIPS, *far])
    others = [*_SHIPS, "up-remove-objects search-local object-data-id g:== gl-ship-id"]
    rules.rule([*known, "goal gl-landing-step 4"], [*others, *far])
    return "\n".join(rules.lines) + "\n\n"


def _emptied() -> str:
    """Return the rules that send the ship home as soon as nobody is left aboard.

    That is when all who live stand ashore, or when those ashore have become no more since the last look: one who fell
    on the beach is not waited for.
    """
    rules = Rules()  # `gl-emptied` has its number from the rules of loading, which stand before these.
    at_beach = [
        "timer-triggered 6",
        "goal gl-landing-step 4",
        "goal gl-emptied 0",
        "up-compare-goal gl-time g:< gl-landing-at",
    ]
    living = ["up-full-reset-search", "up-set-group search-local c: landing", "up-get-search-state gl-living"]
    rules.rule(at_beach, ["up-modify-goal gl-ashore-before g:= gl-onshore", *living])
    ashore = [*the_ship(), "up-set-target-object search-local c: 0", "up-get-point position-object gl-ship-x"]
    ashore += ["up-reset-search 1 1 0 0"]
    ashore += [f"up-find-local c: {kind}-class c: 40" for kind in ON_FOOT]
    first = len(ashore)  # In two rules, or one is longer than the game takes.
    ashore += ["up-remove-objects search-local object-data-group-flag != landing"]
    ashore += ["up-set-target-point gl-ship-x", "up-remove-objects search-local object-data-distance c:<= 1"]
    ashore += ["up-set-target-point gl-inland-x"]
    ashore += ["up-remove-objects search-local object-data-distance c:> landed-reach"]
    rules.rule(at_beach, ashore[:first])
    rules.rule(at_beach, [*ashore[first:], "up-get-search-state gl-onshore"])
    home = ["set-goal gl-emptied 1", *the_ship(), "up-target-point gl-harbour-x action-move -1 -1"]
    some = [*at_beach, "up-compare-goal gl-onshore > 0"]
    rules.rule([*some, "up-compare-goal gl-onshore g:>= gl-living"], home)
    rules.rule([*some, "up-compare-goal gl-onshore g:== gl-ashore-before"], home)
    return "\n".join(rules.lines) + "\n\n"


def _departure() -> str:
    """Return the rules that stand where the ship left, whoever was aboard."""
    rules = Rules()
    living = ["up-full-reset-search", "up-set-group search-local c: landing", "up-get-search-state gl-living"]
    rules.rule(DUE, living)
    count = [*the_ship(), "up-set-target-object search-local c: 0"]
    count += ["up-get-point position-object gl-ship-x", "up-reset-search 1 1 0 0"]
    count += [f"up-find-local c: {kind}-class c: 40" for kind in ON_FOOT]
    count += ["up-remove-objects search-local object-data-group-flag != landing"]
    count += ["up-set-target-point gl-ship-x", "up-remove-objects search-local object-data-distance c:<= 1"]
    rules.rule(DUE, count)
    rules.rule(
        DUE,
        [
            "up-get-search-state gl-onshore",
            "up-modify-goal gl-aboard g:= gl-living",  # Who fell on the way is not aboard.
            "up-modify-goal gl-aboard g:- gl-onshore",
            # Half a ship, or all who were picked where those are fewer. Never nobody.
            "up-modify-goal gl-least g:= gl-landing-size",
            "up-modify-goal gl-least c:+ 1",
            "up-modify-goal gl-least c:/ 2",
            "up-modify-goal gl-least g:min gl-living",
            "up-modify-goal gl-least c:max 1",
            "up-modify-goal gl-aboard g:+ gl-kept",
        ],
    )
    sails = ["set-goal gl-landing-step 4", "set-goal gl-ashore landing-inland", "set-goal gl-tries 0"]
    sails += [
        "set-goal gl-kept 0",
        "set-goal gl-emptied 0",
        "set-goal gl-onshore 0",
        "up-modify-goal gl-landing-at c:+ landing-sails",
    ]
    sails += [*the_ship(), "up-target-point gl-beach-x action-unload -1 -1"]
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
    rules.rule(
        ["true"],
        [
            "set-goal gl-harbour-kept 0",
            "set-goal gl-ship-id -1",
            "set-goal gl-living 0",
            "set-goal gl-ashore-before 0",
            "set-goal gl-ship-seen 0",
            "set-goal gl-landing-step 0",
            "disable-self",
        ],
    )
    # A ship that was sunk or converted took whoever was aboard with it.
    kept = ["timer-triggered 6", "up-compare-goal gl-kept > 0"]
    rules.rule(kept, [*the_ship(), "up-get-search-state gl-ship-seen"])
    rules.rule([*kept, "up-compare-goal gl-ship-seen < 1"], ["set-goal gl-kept 0"])
    # A ship with men aboard from before stays the ship of the voyage.
    rules.rule(["goal gl-landing-step 2", "goal gl-kept 0"], _chosen())
    marks = {
        "; loading\n": "\n".join(rules.lines) + "\n\n" + _harbour_and_others(),
        "; departure\n": _emptied() + _departure(),
        "    ; the-ship-to-board\n": "".join(f"    ({each})\n" for each in the_ship()),
        "    ; picked\n": "    (up-get-search-state gl-picked)\n",
        "    ; the-ship-at-sea\n": "".join(f"    ({each})\n" for each in the_ship()),
    }
    for mark, text in marks.items():
        if not (times := part.count(mark)):
            raise ValueError(f"The script of a landing has no `{mark.strip()}`.")
        part = part.replace(mark, text, times)
    return part
