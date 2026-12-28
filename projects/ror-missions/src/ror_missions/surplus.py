"""Makes the waves of Hard larger late in a mission, by some of those who would only stand at home.

The waves stop growing at the largest size of the sheet, and a town goes on training: in Siege in Canaan 55 to 77
soldiers stood at home while waves of 16 left. The owner, 2026-12-28, #4070: larger waves, only on Hard and after
minute 20. A wave takes a quarter of those beyond its size and the guards, and never more than half of the largest
wave on top, so that the town is not left empty.

Only a town that attacks by land in waves of its own, and that its sheet does not call weak. Nothing of it stays: what
is added to the size is taken off again after the pick, so the sizes of the sheet grow as before.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import MINUTE, Settings

HARD = "difficulty <= 1"
FROM = 20 * MINUTE
PART = 4  # A wave takes one in so many of those who are spare,
MOST = 2  # and never more than the largest wave of the sheet divided by this,
STEP = 2 * MINUTE  # nor more than one for every so long after `FROM`.


def takes_the_spare(settings: Settings) -> bool:
    """Say whether his later waves are larger on Hard.

    Waves by sea are as large as before: a transport holds no more, and warships are not trained for it.
    """
    town, attack = settings.get("town"), settings.get("attack", {})
    return town is not None and not town.get("weak") and not attack.get("how") and "follows" not in attack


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
            "up-modify-goal gl-extra g:= gl-ready",
            "up-modify-goal gl-extra g:- gl-wave-size",
            "up-modify-goal gl-extra c:max 0",
            f"up-modify-goal gl-extra c:/ {PART}",
            "up-modify-goal gl-extra-most g:= gl-largest",
            f"up-modify-goal gl-extra-most c:/ {MOST}",
            "up-modify-goal gl-extra g:min gl-extra-most",
            # One more for every so long after the start. The game rounds to the nearest, so half a step comes off.
            "up-modify-goal gl-extra-most g:= gl-time",
            f"up-modify-goal gl-extra-most c:- {FROM + STEP // 2}",
            f"up-modify-goal gl-extra-most c:/ {STEP}",
            "up-modify-goal gl-extra-most c:max 0",
            "up-modify-goal gl-extra g:min gl-extra-most",
            "up-modify-goal gl-wave-size g:+ gl-extra",
        ],
    )


def take_the_spare_off(rules: Rules, settings: Settings) -> None:
    """Give the wave its size of the sheet again. This stands after the pick."""
    if takes_the_spare(settings):
        rules.rule([HARD], ["up-modify-goal gl-wave-size g:- gl-extra"])
