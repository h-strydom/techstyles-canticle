"""Small late attacks from a city that otherwise only guards a thing (#4308).

Babylon of the Raid on Babylon has no villagers. Its buildings bring resources (trickle.py), it trains soldiers, and
late in the mission a few of them walk out against the person, never so many that too few stand at home. When the person
takes the thing, whoever is out belongs to the wave that goes after it (waves.py).
"""

from ror_missions.cursor import UnreadableError
from ror_missions.our_scripts import Rules
from ror_missions.settings import MINUTE, Raids, Settings

# Two raids can be out at once, each with a group and an end of its own. No post of neighbours.py stands in Babylon.
PARTIES = {"raid": 7, "raid-two": 9}
FEWEST = 1  # So few are not worth a raid. The first one of Easy is two.
LASTS = 10 * MINUTE  # Then whoever is left goes home.
BETWEEN = 10  # Seconds between two orders.
STANDS = 6  # So often in a row a raid stood with nothing near: after a minute it goes home.
# Not Priests: they stay with the thing.
SOLDIERS = tuple(
    f"up-find-local c: {name}-class c: 40" for name in ("infantry", "archery", "cavalry", "cavalry-archer")
)
UNSPENT = "up-remove-objects search-local object-data-group-flag > 0"  # Not a guard, and not out already.
# Raids and a landing are alternatives: one player never has both, so their parts never stand in one script and may
# keep numbers in the same goals, of which none is free for each of them (4344).
NEVER_WITH = "landing"
GOALS = {
    "gl-raid-found": 383,
    "gl-raid-mark": 388,
    "gl-raid-at": 499,
    "gl-raid-size": 500,
    "gl-raid-turn": 501,
    "gl-raid-now": 502,
    "gl-raid-most": 490,
}
# Points take two goals.
POINTS = {"gl-raid-x": 503, "gl-raid-foe-x": 505, "gl-raid-moved": 491}
OF_A_PARTY = {"gl-ends": 507, "gl-stuck": 509, "gl-last": 511}  # For the first, and two on for the second.


def takes_all(rules: Rules, settings: Settings) -> None:
    """Have a wave that goes after the thing take everybody, also who was trained since for raids.

    Its rules stand before those of the pick.
    """
    if "raids" in settings:
        everybody = ["up-modify-goal gl-wave-size g:= gl-ready", "up-modify-goal gl-wave-size c:max 1"]
        rules.rule(["goal gl-called 1"], everybody)


def raids(settings: Settings, levels: dict[str, str]) -> str:
    """Return the rules of the raids, none for who has none. `levels` names the fact of each level, the easiest first.

    They stand after those of the waves, which say whether the person has the thing.
    """
    if not (plan := settings.get("raids")):
        return ""
    if NEVER_WITH in settings:
        raise UnreadableError("An opponent has raids or a landing, never both: their goals are the same numbers.")
    rules = Rules()
    for name, value in (GOALS | POINTS | PARTIES).items():
        rules.constant(name, value)
    rules.constant("gl-raid-others", GOALS["gl-raid-found"] + 2)
    for place, party in enumerate(PARTIES):
        rules.constant(f"gl-ends-{party}", OF_A_PARTY["gl-ends"] + place)
        rules.constant(f"gl-stuck-{party}", OF_A_PARTY["gl-stuck"] + place)
    rules.constant("gl-last-raid", OF_A_PARTY["gl-last"])
    rules.constant("gl-last-raid-two", 456)
    zeros = [f"set-goal gl-{what}-{party} 0" for party in PARTIES for what in ("ends", "stuck")]
    rules.rule(
        ["true"],
        [
            *zeros,
            "set-goal gl-raid-turn 0",
            "set-goal gl-raid-others 0",
            "set-goal gl-raid-moved 0",
            "set-goal gl-raid-mark 0",
            f"enable-timer 7 {BETWEEN}",
            "disable-self",
        ],
    )
    for fact, first, (size, most) in zip(levels.values(), plan["first"], plan["size"], strict=True):
        due = [f"set-goal gl-raid-at {round(first * MINUTE)}", f"set-goal gl-raid-size {size}"]
        rules.rule([fact], [*due, f"set-goal gl-raid-most {most}", "disable-self"])
    for turn, party in enumerate(PARTIES):  # A pass after the group, when the game counts it.
        due = [f"goal gl-raid-mark {turn + 1}"]
        rules.rule(due, [f"up-modify-group-flag 1 c: {party}", "set-goal gl-raid-mark 0"])
    _count(rules)
    for turn, party in enumerate(PARTIES):
        _pick(rules, plan, turn, party)
    for party in PARTIES:
        _march(rules, party)
        _end(rules, party)
    rules.rule(["timer-triggered 7"], ["disable-timer 7", f"enable-timer 7 {BETWEEN}"])
    return "\n".join(rules.lines)


def _count(rules: Rules) -> None:
    theirs = "up-remove-objects search-local object-data-group-flag g:== gl-guard-mark"  # They are not free.
    count = ["up-full-reset-search", *SOLDIERS, UNSPENT, theirs, "up-get-search-state gl-raid-found"]
    free = ["up-modify-goal gl-raid-now g:= gl-raid-found", "up-modify-goal gl-raid-now g:- gl-watch-lack"]
    rules.rule(["true"], [*count, *free, "up-modify-goal gl-raid-now g:min gl-raid-size"])


def _pick(rules: Rules, plan: Raids, turn: int, party: str) -> None:
    due = [
        f"goal gl-raid-turn {turn}",
        "goal gl-called 0",
        "up-compare-goal gl-time g:>= gl-raid-at",
        f"up-compare-goal gl-raid-now c:> {FEWEST}",
    ]
    nearest = ["up-set-target-point gl-camp-x", "up-clean-search search-local object-data-distance search-order-asc"]
    pick = [
        f"up-modify-group-flag 0 c: {party}",
        f"up-reset-group c: {party}",
        "up-full-reset-search",
        *SOLDIERS,
        UNSPENT,
        "up-remove-objects search-local object-data-group-flag g:== gl-guard-mark",  # Theirs, which `UNSPENT` keeps.
        *nearest,
        "up-remove-objects search-local object-data-index g:>= gl-raid-now",
        f"up-create-group 0 0 c: {party}",
    ]
    rules.rule(due, pick)
    after = [
        f"up-modify-goal gl-ends-{party} g:= gl-time",
        f"up-modify-goal gl-ends-{party} c:+ {LASTS}",
        f"set-goal gl-stuck-{party} 0",
        "up-modify-goal gl-raid-at g:= gl-time",
        f"up-modify-goal gl-raid-at c:+ {round(plan['pause'] * MINUTE)}",
        f"up-modify-goal gl-raid-size c:+ {plan['grows']}",
        "up-modify-goal gl-raid-size g:min gl-raid-most",
        f"set-goal gl-raid-turn {1 - turn}",
        f"set-goal gl-raid-mark {turn + 1}",
    ]
    rules.rule(due, after)


def _march(rules: Rules, party: str) -> None:
    out = ["timer-triggered 7", f"up-group-size c: {party} > 0"]
    look = [
        "up-full-reset-search",
        f"up-set-group search-local c: {party}",
        "up-set-target-object search-local c: 0",
        "up-get-point position-object gl-raid-x",
        "up-set-target-point gl-raid-x",
        f"up-get-point-distance gl-raid-x gl-last-{party} gl-raid-moved",
        f"up-copy-point gl-last-{party} gl-raid-x",
        "up-copy-point gl-raid-foe-x gl-camp-x",
        "up-find-remote c: building-class c: 40",
        "up-find-remote c: villager-class c: 40",
        "up-clean-search search-remote object-data-distance search-order-asc",
    ]
    rules.rule(out, [*look, "up-get-search-state gl-raid-found"])
    seen = ["up-set-target-object search-remote c: 0"]
    rules.rule([*out, "up-compare-goal gl-raid-others > 0", *seen], ["up-get-point position-object gl-raid-foe-x"])
    # Who stands with nothing near is before something that he cannot pass.
    rules.rule(out, [f"up-modify-goal gl-stuck-{party} c:+ 1"])
    rules.rule([*out, "up-compare-goal gl-raid-moved >= 2"], [f"set-goal gl-stuck-{party} 0"])
    near = ["up-reset-search 0 0 1 1", "up-set-target-point gl-raid-x", "up-filter-distance c: -1 c: 10"]
    near += ["up-find-remote c: building-class c: 40", "up-find-remote c: villager-class c: 40"]
    rules.rule(out, [*near, "up-get-search-state gl-raid-found"])
    rules.rule([*out, "up-compare-goal gl-raid-others > 0"], [f"set-goal gl-stuck-{party} 0"])
    rules.rule(out, ["up-target-point gl-raid-foe-x action-attack-move -1 -1"])


def _end(rules: Rules, party: str) -> None:
    """Send home who has been out too long or stands, and give up the group when the thing is taken."""
    leave = [f"up-modify-group-flag 0 c: {party}", f"up-reset-group c: {party}", f"set-goal gl-stuck-{party} 0"]
    home = [
        "up-full-reset-search",
        f"up-set-group search-local c: {party}",
        "up-target-point gl-home-x action-move -1 -1",
    ]
    for over in (f"up-compare-goal gl-time g:>= gl-ends-{party}", f"up-compare-goal gl-stuck-{party} c:>= {STANDS}"):
        rules.rule([over, f"up-group-size c: {party} > 0", "goal gl-called 0"], [*home, *leave])
    rules.rule(["goal gl-called 1"], leave)
