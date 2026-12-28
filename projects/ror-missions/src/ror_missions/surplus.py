"""Makes the waves of Hard larger late in a mission, by some of those who would only stand at home.

The waves stop growing at the largest size of the sheet, and a town goes on training: in Siege in Canaan 55 to 77
soldiers stood at home while waves of 16 left. The owner, 2026-12-28, #4070: larger waves, only on Hard. Then, after
playing it, "Still too easy" (#4285). So from minute 15 a wave takes one more for every minute, up to twice the largest
wave of the sheet. It never takes more than three in five of those who may leave, so the others stay with the guards. A
rich town takes four in five, and as large a wave as that allows at once.

Only a town that attacks by land in waves of its own, and that its sheet does not call weak. Whose attacks do not
press (settings.py) keeps the smaller help that he had: from minute 20 a quarter of those beyond the size, up to half
the largest wave, one more for every two minutes. Nothing of it stays: what is added to the size is taken off again
after the pick, so the sizes of the sheet grow as before.
"""

from ror_missions.our_scripts import Rules
from ror_missions.settings import MINUTE, Settings, presses

HARD = "difficulty <= 1"
FROM = 15 * MINUTE
STEP = MINUTE  # One more soldier for every so long after `FROM`,
TIMES = 2  # up to so often the largest wave of the sheet,
FIFTHS = 3  # and so many in five of those who may leave at most.
GROUP = 40  # A group of the game holds no more.
RICH = ("food-amount >= 800", "wood-amount >= 800")  # So much lies unused with a town that is rich,
RICH_FIFTHS = 4  # whose waves take so many in five of those who may leave, from the same minute on and at once.
# Whose attacks do not press: from minute 20, a quarter of the spare, half the largest wave, one for every two minutes.
CALM_FROM, CALM_STEP, CALM_PART, CALM_MOST = 20 * MINUTE, 2 * MINUTE, 4, 2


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
    add = "up-modify-goal gl-wave-size g:+ gl-extra"
    if not presses(settings):
        rules.rule([HARD, f"up-compare-goal gl-time c:>= {CALM_FROM}"], [*_calm(), add])
        return
    for name, goal in {"gl-fifths": 279, "gl-last": 282, "gl-noted": 283}.items():
        rules.constant(name, goal)
    rules.rule([HARD], [f"set-goal gl-last {GROUP}", "set-goal gl-noted 0", "disable-self"])
    late = f"up-compare-goal gl-time c:>= {FROM}"
    rules.rule(
        [HARD, late],
        [
            # One for every step since the start. The game rounds to the nearest, so half a step comes off.
            "up-modify-goal gl-extra g:= gl-time",
            f"up-modify-goal gl-extra c:- {FROM + STEP // 2}",
            f"up-modify-goal gl-extra c:/ {STEP}",
            "up-modify-goal gl-fifths g:= gl-ready",
            f"up-modify-goal gl-fifths c:* {FIFTHS}",
        ],
    )
    if "monument" not in settings.get("town", {}):  # Whoever builds one keeps its wood for it.
        rules.rule(
            [HARD, late, *RICH],
            [
                f"set-goal gl-extra {GROUP}",
                "up-modify-goal gl-fifths g:= gl-ready",
                f"up-modify-goal gl-fifths c:* {RICH_FIFTHS}",
            ],
        )
    rules.rule([HARD, late], [*_within(), add])


def _within() -> list[str]:
    """Keep the extra soldiers within those who may leave, and within what a wave and a group hold."""
    return [
        "up-modify-goal gl-extra-most g:= gl-fifths",
        "up-modify-goal gl-extra-most c:/ 5",
        "up-modify-goal gl-extra-most g:- gl-wave-size",
        "up-modify-goal gl-extra g:min gl-extra-most",
        "up-modify-goal gl-extra-most g:= gl-largest",
        f"up-modify-goal gl-extra-most c:* {TIMES}",
        f"up-modify-goal gl-extra-most c:min {GROUP}",
        "up-modify-goal gl-extra-most g:- gl-wave-size",
        "up-modify-goal gl-extra g:min gl-extra-most",
        # Pay grows, and no wall comes out of nowhere: at most half more than the last wave.
        "up-modify-goal gl-extra-most g:= gl-last",
        "up-modify-goal gl-extra-most c:* 3",
        "up-modify-goal gl-extra-most c:/ 2",
        "up-modify-goal gl-extra-most g:- gl-wave-size",
        "up-modify-goal gl-extra g:min gl-extra-most",
        "up-modify-goal gl-extra c:max 0",
    ]


def _calm() -> list[str]:
    return [
        "up-modify-goal gl-extra g:= gl-ready",
        "up-modify-goal gl-extra g:- gl-wave-size",
        "up-modify-goal gl-extra c:max 0",
        f"up-modify-goal gl-extra c:/ {CALM_PART}",
        "up-modify-goal gl-extra-most g:= gl-largest",
        f"up-modify-goal gl-extra-most c:/ {CALM_MOST}",
        "up-modify-goal gl-extra g:min gl-extra-most",
        "up-modify-goal gl-extra-most g:= gl-time",
        f"up-modify-goal gl-extra-most c:- {CALM_FROM + CALM_STEP // 2}",
        f"up-modify-goal gl-extra-most c:/ {CALM_STEP}",
        "up-modify-goal gl-extra-most c:max 0",
        "up-modify-goal gl-extra g:min gl-extra-most",
    ]


def take_the_spare_off(rules: Rules, settings: Settings) -> None:
    """Give the wave its size of the sheet again. This stands after the pick."""
    if not takes_the_spare(settings):
        return
    if presses(settings):
        # Once for each wave, in the pass of its pick, while the size still holds what was added.
        left = [HARD, "goal gl-left 1", "goal gl-noted 0"]
        rules.rule(left, ["up-modify-goal gl-last g:= gl-wave-size", "set-goal gl-noted 1"])
        rules.rule([HARD, "up-compare-goal gl-left != 1"], ["set-goal gl-noted 0"])
    rules.rule([HARD], ["up-modify-goal gl-wave-size g:- gl-extra"])
