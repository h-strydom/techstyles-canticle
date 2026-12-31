"""Adds behind the general script of an opponent the parts that need the map or know his player."""

from ror_missions import gives_up
from ror_missions.forage import forage
from ror_missions.forage_search import HARD
from ror_missions.on_hard import on_hard
from ror_missions.originals import Original
from ror_missions.settings import Settings
from ror_missions.trickle import gift
from ror_missions.turned import only_his_own


def appended(text: str, original: Original, mission: str, number: int, settings: Settings) -> str:
    """Return his script with these parts behind it."""
    player = original.players[number - 1]
    if foraging := forage(player, settings, original.width):
        foraging = only_his_own(foraging, number, before=text, only=[HARD])
        text = f"{text}\n{foraging}\n"
    if raised := on_hard(settings, text):
        text = f"{text}\n{raised}\n"
    if quits := gives_up.part(original, mission, number, settings, fed=gift(player, mission) is not None):
        text = f"{text}\n{quits}\n"
    return text
