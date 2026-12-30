"""Adds behind the general script of an opponent the parts that need the map or know his player."""

from ror_missions import gives_up
from ror_missions.forage import forage
from ror_missions.originals import Original
from ror_missions.our_scripts import in_numbers
from ror_missions.settings import Settings
from ror_missions.siege import siege_rules
from ror_missions.trickle import gift


def appended(text: str, original: Original, mission: str, number: int, settings: Settings) -> str:
    """Return his script with these parts behind it."""
    player = original.players[number - 1]
    if settings.get("attack", {}).get("wall_siege"):
        text = f"{text}\n{in_numbers(siege_rules(settings))}\n"
    if foraging := forage(player, settings, original.width):
        text = f"{text}\n{foraging}\n"
    if quits := gives_up.part(original, mission, number, settings, fed=gift(player, mission) is not None):
        text = f"{text}\n{quits}\n"
    return text
