"""Writes the parts of a script for an opponent whose waves do more than march at the person.

He can take one place after the other, and turn on the person when the person hits him.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import Attack

PERSON = 1
EVERYONE = 200  # A wave this large takes all who can leave.
JUST_NOW = 2000  # Milliseconds in which a hit counts.
THERE = 8  # Tiles from its place where a wave has arrived.
LOOKS = 4  # So often a wave looks around there, every 6 seconds, before it goes on.


def _turns_to(number: int) -> list[str]:
    return [f"set-strategic-number sn-{name}-player-number {number}" for name in ("focus", "target")]


def provoked(rules: Rules, attack: Attack, person: tuple[int, int]) -> None:
    """Send everybody for the person as soon as he hits something of his."""
    if not attack.get("provoked"):
        return
    for name, value in {
        **{"gl-struck-time": 131, "gl-struck-player": 132, "gl-struck-by": 133, "gl-struck-class": 134},
        "gl-struck": 135,
    }.items():
        rules.constant(name, value)
    rules.rule(["true"], ["set-goal gl-struck 0", "disable-self"])  # A goal begins with -1.
    rules.rule(["true"], ["up-get-threat-data gl-struck-time gl-struck-player gl-struck-by gl-struck-class"])
    x, y = person
    rules.rule(
        [
            "goal gl-struck 0",
            f"up-compare-goal gl-struck-player == {PERSON}",
            "up-compare-goal gl-struck-time >= 0",
            f"up-compare-goal gl-struck-time < {JUST_NOW}",
        ],
        [
            "set-goal gl-struck 1",
            *_turns_to(PERSON),
            *(f"set-goal gl-camp-x {x}", f"set-goal gl-camp-y {y}"),
            f"set-goal gl-wave-size {EVERYONE}",
            f"set-goal gl-largest {EVERYONE}",
            "up-modify-goal gl-next-wave g:= gl-time",
            "set-goal gl-late 0",
            "up-full-reset-search",
            "up-set-group search-local c: wave",
            "up-modify-group-flag 0 c: wave",
            "up-reset-group c: wave",
        ],
    )


def _stops(rules: Rules, when: list[str], places: list[list[int]]) -> None:
    """Take the next place of the list, and after the last one the first."""
    rules.rule(when, ["up-modify-goal gl-stop c:+ 1"])
    rules.rule([*when, f"up-compare-goal gl-stop > {len(places)}"], ["set-goal gl-stop 1"])
    for number, (x, y) in enumerate(places, start=1):
        rules.rule([*when, f"goal gl-stop {number}"], [f"set-goal gl-camp-x {x}", f"set-goal gl-camp-y {y}"])


def tour(rules: Rules, attack: Attack) -> None:
    """Give each wave the next place of the list as the one to march to. It goes there while it sees no target.

    The order to leave can stand for two passes of the script, so a goal counts each wave once.
    """
    places = attack.get("tour", [])
    if not places:
        return
    for name, value in {"gl-stop": 136, "gl-stopped": 137, "gl-waited": 158}.items():
        rules.constant(name, value)
    rules.rule(["true"], ["set-goal gl-stop 0", "set-goal gl-stopped 0", "set-goal gl-waited 0", "disable-self"])
    _stops(rules, ["goal gl-left 1", "goal gl-stopped 0", *_unprovoked(attack)], places)
    rules.rule(["goal gl-left 1"], ["set-goal gl-stopped 1"])
    rules.rule(["up-compare-goal gl-left != 1"], ["set-goal gl-stopped 0"])


def onward(rules: Rules, attack: Attack) -> None:
    """Send a wave that stands at its place and sees nobody to the next one. It stands behind the search for targets."""
    places = attack.get("tour", [])
    if not places:
        return
    looks = ["timer-triggered 2", "goal gl-order 1", "up-compare-goal gl-found-others < 1"]
    rules.rule(looks, ["up-get-point-distance gl-own-x gl-camp-x gl-distance", "up-modify-goal gl-waited c:+ 1"])
    for busy in ("up-compare-goal gl-order != 1", "up-compare-goal gl-found-others > 0"):
        rules.rule(["timer-triggered 2", busy], ["set-goal gl-waited 0"])
    rules.rule([*looks, f"up-compare-goal gl-distance > {THERE}"], ["set-goal gl-waited 0"])
    leaves = [*looks, f"up-compare-goal gl-waited >= {LOOKS}", *_unprovoked(attack)]
    _stops(rules, leaves, places)
    rules.rule(leaves, ["up-copy-point gl-goal-x gl-camp-x", "set-goal gl-waited 0"])


def _unprovoked(attack: Attack) -> list[str]:
    return ["goal gl-struck 0"] if attack.get("provoked") else []
