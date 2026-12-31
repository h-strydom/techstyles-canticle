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
# A Slinger has a class of his own, and boards as well. Uncounted, the ship sailed while he walked (4354).
ALL_ON_FOOT = (*ON_FOOT, "slinger")  # For a brisk landing. The perfect missions keep their scripts.
DUE = ["timer-triggered 6", "goal gl-landing-step 3", "up-compare-goal gl-time g:>= gl-landing-at"]
# Seen 2026-12-30: the loaded ship lay still for 50 to 60 seconds, the empty one half a minute at the beach, and the
# escort came behind. All three waited for the turn of the script, every 20 seconds. So a brisk landing has a timer of
# its own for what has to be seen at once. The two missions that are perfect as they were keep the old pace (4354).
LOOK = 8  # The timer.
EVERY = 5  # Seconds.
NOW = f"timer-triggered {LOOK}"
SOON = f"or (timer-triggered 6) ({NOW})"  # Either turn: what is counted then is fresh.
AT_THE_HARBOUR = 6  # So near to its place beside the harbour a warship waits for the boarding, in tiles.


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


def _to_the_harbour(aside: tuple[int, int]) -> str:
    """Return the rule that brings the idle warships of an escort beside the transport while the men board."""
    rules = Rules()
    rules.rule(
        [NOW, "goal gl-landing-step 3"],
        [
            "up-full-reset-search",
            "up-find-local c: warship-class c: 10",
            "up-remove-objects search-local object-data-group-flag == wave",
            "up-remove-objects search-local object-data-action != -1",
            f"set-goal gl-ship-x {aside[0]}",  # A point that every count sets before it reads it.
            f"set-goal gl-ship-y {aside[1]}",
            "up-set-target-point gl-ship-x",
            f"up-remove-objects search-local object-data-distance c:<= {AT_THE_HARBOUR}",
            "up-target-point gl-ship-x action-move -1 -1",
        ],
    )
    return "\n".join(rules.lines) + "\n\n"


def turn() -> str:
    """Return the rule that winds the timer of a brisk landing. It stands behind all that waits for it."""
    rules = Rules()
    rules.rule([NOW], [f"disable-timer {LOOK}", f"enable-timer {LOOK} {EVERY}"])
    return "\n".join(rules.lines) + "\n"


def _emptied(*, brisk: bool) -> str:
    """Return the rules that send the ship home as soon as nobody is left aboard.

    That is when all who live stand ashore, or when those ashore have become no more since the last look: one who fell
    on the beach is not waited for.
    """
    rules = Rules()  # `gl-emptied` has its number from the rules of loading, which stand before these.
    at_beach = [
        SOON if brisk else "timer-triggered 6",
        "goal gl-landing-step 4",
        "goal gl-emptied 0",
        "up-compare-goal gl-time g:< gl-landing-at",
    ]
    living = ["up-full-reset-search", "up-set-group search-local c: landing", "up-get-search-state gl-living"]
    before = "up-modify-goal gl-ashore-before g:= gl-onshore"
    rules.rule(at_beach, living if brisk else [before, *living])
    ashore = [*the_ship(), "up-set-target-object search-local c: 0", "up-get-point position-object gl-ship-x"]
    ashore += ["up-reset-search 1 1 0 0"]
    ashore += [f"up-find-local c: {kind}-class c: 40" for kind in (ALL_ON_FOOT if brisk else ON_FOOT)]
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
    slow = ["timer-triggered 6"] if brisk else []  # Over 20 seconds, or one who is still getting off is taken home.
    rules.rule([*some, *slow, "up-compare-goal gl-onshore g:== gl-ashore-before"], home)
    if brisk:  # The count of this turn of 20 seconds, for the next one.
        rules.rule(["timer-triggered 6", *at_beach[1:]], [before])
    return "\n".join(rules.lines) + "\n\n"


def _departure(*, brisk: bool) -> str:
    """Return the rules that stand where the ship left, whoever was aboard."""
    rules = Rules()
    counting = [SOON, "goal gl-landing-step 3"] if brisk else DUE
    if brisk:
        rules.rule([NOW, "goal gl-landing-step 3"], ["up-modify-goal gl-ashore-before g:= gl-onshore"])
    living = ["up-full-reset-search", "up-set-group search-local c: landing", "up-get-search-state gl-living"]
    rules.rule(counting, living)
    count = [*the_ship(), "up-set-target-object search-local c: 0"]
    count += ["up-get-point position-object gl-ship-x", "up-reset-search 1 1 0 0"]
    count += [f"up-find-local c: {kind}-class c: 40" for kind in (ALL_ON_FOOT if brisk else ON_FOOT)]
    count += ["up-remove-objects search-local object-data-group-flag != landing"]
    count += ["up-set-target-point gl-ship-x", "up-remove-objects search-local object-data-distance c:<= 1"]
    rules.rule(counting, count)
    rules.rule(
        counting,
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
    if brisk:  # The voyage counts from now, and nothing of the count at the harbour is left for the beach.
        sails.insert(-1, "up-modify-goal gl-landing-at g:= gl-time")
        sails.append("set-goal gl-ashore-before 0")
    sails += [*the_ship(), "up-target-point gl-beach-x action-unload -1 -1"]
    if brisk:  # Nobody of them stands on land, now and five seconds ago.
        nobody = ["up-compare-goal gl-onshore < 1", "up-compare-goal gl-ashore-before < 1"]
        rules.rule([NOW, "goal gl-landing-step 3", *nobody, "up-compare-goal gl-living > 0"], sails)
    # Half a ship, when the time to board is over. A brisk landing gives who still walks that time once more: with 3 of
    # 6 aboard the ship left the others (Vengeance). All aboard sail at once, by the rule above.
    once_more = ["up-compare-goal gl-tries >= 1"] if brisk else []
    rules.rule([*DUE, "up-compare-goal gl-aboard g:>= gl-least", *once_more], sails)
    later = ["up-modify-goal gl-landing-at g:= gl-time"]
    again = ["up-modify-goal gl-tries c:+ 1", *later, f"up-modify-goal gl-landing-at c:+ {AGAIN}", *_board_again()]
    rules.rule([*DUE, f"up-compare-goal gl-tries < {WAITS}"], again)
    stays = ["set-goal gl-landing-step 0", "set-goal gl-tries 0", "up-modify-goal gl-kept g:= gl-aboard", *later]
    stays += ["up-modify-goal gl-landing-at g:+ gl-landing-pause"]
    stays += ["up-full-reset-search", "up-set-group search-local c: landing", "up-modify-group-flag 0 c: landing"]
    rules.rule(DUE, stays)
    return "\n".join(rules.lines) + "\n\n"


def loaded(part: str, *, brisk: bool, aside: tuple[int, int] | None) -> str:
    """Write the rules of loading into the script of a landing, at the marks of `general/landing.per`."""
    rules = Rules()
    for name, goal in GOALS.items():
        rules.constant(name, goal)
    first = ["set-goal gl-tries 0", "set-goal gl-kept 0", "set-goal gl-aboard 0", "set-goal gl-least 0"]
    rules.constant("gl-emptied", EMPTIED)
    rules.rule(["true"], [*first, "set-goal gl-emptied 0", "set-goal gl-onshore 0", "disable-self"])
    if brisk:
        rules.rule(["true"], [f"enable-timer {LOOK} {EVERY}", "disable-self"])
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
        # Behind the departure: a ship that sails in this pass takes its escort along, and no order to the harbour.
        "; departure\n": _emptied(brisk=brisk)
        + _departure(brisk=brisk)
        + (_to_the_harbour(aside) if brisk and aside else ""),
        "    ; the-ship-to-board\n": "".join(f"    ({each})\n" for each in the_ship()),
        # As many on land as a ship holds, so that the first count after this is not believed alone.
        "    ; picked\n": "    (up-get-search-state gl-picked)\n"
        + ("    (up-modify-goal gl-onshore g:= gl-landing-size)\n" if brisk else ""),
        "    ; the-ship-at-sea\n": "".join(f"    ({each})\n" for each in the_ship()),
    }
    for mark, text in marks.items():
        if not (times := part.count(mark)):
            raise ValueError(f"The script of a landing has no `{mark.strip()}`.")
        part = part.replace(mark, text, times)
    return part
