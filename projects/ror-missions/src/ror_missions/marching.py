"""Gives the orders of a wave on the way: its goal, the walls before it and whoever stands."""

from ror_missions.our_scripts import script
from ror_missions.settings import Attack

FIRST_ABILITY = "; The first ability of every opponent."


def march(attack: Attack, *, siege: bool, breaches: bool = False) -> str:
    """Give the orders of a wave on the way. Only one by land with siege weapons has a part for them."""
    part = script("general/siege-walls") + "\n" if siege and not attack.get("how") else ""
    # Who follows a thing stands at it on purpose, and ships and archers on horses have orders of their own.
    stuck = script("general/stuck") + "\n" if not attack.get("how") and "follows" not in attack else ""
    wall = script("general/breach") + "\n" if stuck and breaches else ""
    # The breach stands in front of the older order onto a wall, and takes its place where it holds.
    text = script("general/march").replace(FIRST_ABILITY, wall + FIRST_ABILITY)
    return text.replace("; siege-at-walls\n", part).replace("; stuck\n", stuck)
