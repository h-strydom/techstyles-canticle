"""Writes the parts of a script for an opponent whose waves do more than march at the person.

He can have another foe, take one place after the other, and turn on the person when the person hits him.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import Attack

PERSON = 1
EVERYONE = 200  # A wave this large takes all who can leave.
JUST_NOW = 2000  # Milliseconds in which a hit counts.


def _turns_to(number: int) -> list[str]:
    return [f"set-strategic-number sn-{name}-player-number {number}" for name in ("focus", "target")]


def foe(rules: Rules, attack: Attack) -> None:
    """Look for the things of another player than the person, such as those of an ally of his."""
    if number := attack.get("foe"):
        rules.rule(["true"], [*_turns_to(number), "disable-self"])


def provoked(rules: Rules, attack: Attack, person: tuple[int, int]) -> None:
    """Send everybody for the person as soon as he hits something of his."""
    if not attack.get("provoked"):
        return
    for name, value in {
        **{"gl-struck-time": 111, "gl-struck-player": 112, "gl-struck-by": 113, "gl-struck-class": 114},
        "gl-struck": 116,
    }.items():
        rules.constant(name, value)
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
            "up-reset-group c: wave",
        ],
    )


def tour(rules: Rules, attack: Attack) -> None:
    """Give each wave the next place of the list as the one to march to. It goes there while it sees no target.

    The order to leave can stand for two passes of the script, so a goal counts each wave once.
    """
    places = attack.get("tour", [])
    if not places:
        return
    rules.constant("gl-stop", 115)
    rules.constant("gl-stopped", 117)
    fresh = [
        "goal gl-order 8",
        "goal gl-stopped 0",
        *(["goal gl-struck 0"] if attack.get("provoked") else []),
    ]
    rules.rule(fresh, ["up-modify-goal gl-stop c:+ 1"])
    rules.rule([*fresh, f"up-compare-goal gl-stop > {len(places)}"], ["set-goal gl-stop 1"])
    for number, (x, y) in enumerate(places, start=1):
        rules.rule([*fresh, f"goal gl-stop {number}"], [f"set-goal gl-camp-x {x}", f"set-goal gl-camp-y {y}"])
    rules.rule(["goal gl-order 8"], ["set-goal gl-stopped 1"])
    rules.rule(["up-compare-goal gl-order != 8"], ["set-goal gl-stopped 0"])
