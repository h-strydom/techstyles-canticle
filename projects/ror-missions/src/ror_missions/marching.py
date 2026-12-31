"""Gives the orders of a wave on the way: its goal, the walls before it and whoever stands."""

from ror_missions.our_scripts import script
from ror_missions.settings import Attack, Settings

FIRST_ABILITY = "; The first ability of every opponent."


def breaches_walls(attack: Attack, settings: Settings) -> bool:
    """Say whether his waves break walls: they march by land to a goal. The calls have the goals of a breach."""
    return not attack.get("how") and "follows" not in attack and "calls" not in settings


def in_front(fight: str, *, breaches: bool) -> list[str]:
    """Give the parts that pick the targets of a wave on the way. A breach stands before what they order."""
    hold = [script("general/breach-hold")] if breaches else []
    return [script("general/wave"), *hold, script(fight)]


def march(attack: Attack, *, siege: bool, breaches: bool = False) -> str:
    """Give the orders of a wave on the way. Only one by land with siege weapons has a part for them."""
    part = script("general/siege-walls") + "\n" if siege and not attack.get("how") else ""
    # Who follows a thing stands at it on purpose, and ships and archers on horses have orders of their own.
    stuck = script("general/stuck") + "\n" if not attack.get("how") and "follows" not in attack else ""
    wall = (
        "".join(script(f"general/{name}") + "\n" for name in ("breach", "breach-strike")) if stuck and breaches else ""
    )
    # The breach stands in front of the older order onto a wall, and takes its place where it holds.
    text = script("general/march").replace(FIRST_ABILITY, wall + FIRST_ABILITY)
    return text.replace("; siege-at-walls\n", part).replace("; stuck\n", stuck)
