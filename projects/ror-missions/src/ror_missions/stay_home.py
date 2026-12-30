"""Keeps at home who is not in a wave on land while it leaves (4330).

The game has a computer player's soldiers help each other within 25 tiles (`general/start.per`), so those at home
walked after the wave: of 21 soldiers of Lord of the Euphrates 4 were picked and about 14 came (seen 2026-12-29). While
a wave leaves and for a minute after, they go 12 tiles only, on Easy and Moderate. When the town itself is attacked,
it is 25 again at once.
"""

from ror_missions.following import GUARDS_WITHIN
from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings

HELPS = 25  # What `general/start.per` sets for every player.
GOALS = {"gl-stay": 256, "gl-stay-until": 179}
LASTS = 60  # Seconds. By then a wave on foot is more than 25 tiles from home.
PICKED = "(up-create-group 0 0 c: wave)"
BELOW_HARD = "difficulty >= 2"  # On Hard they follow as before: its attacks are to be hard.


def _far(settings: Settings) -> int:
    """Give how far his soldiers go to help each other when no wave leaves."""
    attack = settings.get("attack", {})
    if "follows" in attack or attack.get("within"):
        return GUARDS_WITHIN
    return settings.get("helps", HELPS)


def stays_home(text: str, settings: Settings) -> str:
    """Write the rules into a script of an opponent whose waves walk or ride."""
    far = _far(settings)
    if (
        "as_in_930" in settings
        or settings.get("attack", {}).get("how") == "ships"
        or far <= GUARDS_WITHIN
        or PICKED not in text
    ):
        return text
    rules = Rules()
    for name, goal in GOALS.items():
        rules.constant(name, goal)
    rules.rule(["true"], ["set-goal gl-stay 0", "set-goal gl-stay-until 0", "disable-self"])
    distance = "set-strategic-number sn-enemy-sighted-response-distance {}"
    leaves = ["set-goal gl-stay 2", "up-modify-goal gl-stay-until g:= gl-time"]
    leaves += [f"up-modify-goal gl-stay-until c:+ {LASTS}", distance.format(GUARDS_WITHIN)]
    rules.rule(["goal gl-stay 1", BELOW_HARD], leaves)
    over = "or (town-under-attack) (up-compare-goal gl-time g:>= gl-stay-until)"
    rules.rule(["goal gl-stay 2", over], ["set-goal gl-stay 0", distance.format(far)])
    # In front of the rule that picks a wave: its men have their orders in a later pass, when the number holds.
    head, *found = text.split("(defrule")
    first = next(place for place, rule in enumerate(found) if PICKED in rule)
    picks = [rule.replace(PICKED, f"{PICKED}\n    (set-goal gl-stay 1)") for rule in found]
    parts = ["", *(f"(defrule{rule}" for rule in picks)]
    parts.insert(first + 1, "\n".join(rules.lines) + "\n\n")
    return head + "".join(parts)
