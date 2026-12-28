"""Makes the waves of Hard larger late in a mission, by some of those who would only stand at home.

The waves stop growing at the largest size of the sheet, and a town goes on training: in Siege in Canaan 55 to 77
soldiers stood at home while waves of 16 left. The owner, 2026-12-28, #4070: larger waves, only on Hard. Then, after
playing it, "Still too easy" (#4285). So from minute 15 a wave takes one more for every minute, up to twice the largest
wave of the sheet. It never takes more than three in five of those who may leave, so the others stay with the guards.

Only a town that attacks by land in waves of its own, and whose attacks press (settings.py). Nothing of it stays: what
is added to the size is taken off again after the pick, so the sizes of the sheet grow as before.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import MINUTE, Settings, presses

HARD = "difficulty <= 1"
FROM = 15 * MINUTE
STEP = MINUTE  # One more soldier for every so long after `FROM`,
TIMES = 2  # up to so often the largest wave of the sheet,
FIFTHS = 3  # and so many in five of those who may leave at most.
GROUP = 40  # A group of the game holds no more.


def takes_the_spare(settings: Settings) -> bool:
    """Say whether his later waves are larger on Hard.

    Waves by sea are as large as before: a transport holds no more, and warships are not trained for it.
    """
    attack = settings.get("attack", {})
    return presses(settings) and bool(attack) and not attack.get("how")


def add_the_spare(rules: Rules, settings: Settings) -> None:
    """Make the wave that may leave now larger. This stands before the pick. `gl-ready` counts no guard."""
    if not takes_the_spare(settings):
        return
    for name, number in {"gl-extra": 410, "gl-extra-most": 411}.items():
        rules.constant(name, number)
    rules.rule([HARD], ["set-goal gl-extra 0"])
    rules.rule(
        [HARD, f"up-compare-goal gl-time c:>= {FROM}"],
        [
            # One for every step since the start. The game rounds to the nearest, so half a step comes off.
            "up-modify-goal gl-extra g:= gl-time",
            f"up-modify-goal gl-extra c:- {FROM + STEP // 2}",
            f"up-modify-goal gl-extra c:/ {STEP}",
            "up-modify-goal gl-extra-most g:= gl-ready",
            f"up-modify-goal gl-extra-most c:* {FIFTHS}",
            "up-modify-goal gl-extra-most c:/ 5",
            "up-modify-goal gl-extra-most g:- gl-wave-size",
            "up-modify-goal gl-extra g:min gl-extra-most",
            "up-modify-goal gl-extra-most g:= gl-largest",
            f"up-modify-goal gl-extra-most c:* {TIMES}",
            f"up-modify-goal gl-extra-most c:min {GROUP}",
            "up-modify-goal gl-extra-most g:- gl-wave-size",
            "up-modify-goal gl-extra g:min gl-extra-most",
            "up-modify-goal gl-extra c:max 0",
            "up-modify-goal gl-wave-size g:+ gl-extra",
        ],
    )


def take_the_spare_off(rules: Rules, settings: Settings) -> None:
    """Give the wave its size of the sheet again. This stands after the pick."""
    if takes_the_spare(settings):
        rules.rule([HARD], ["up-modify-goal gl-wave-size g:- gl-extra"])
