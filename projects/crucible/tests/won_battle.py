"""Plays one battle to a win, as the game would report it."""

from test_session import game_writes, mark_in

from crucible import game_folder
from crucible.screen.melee import Melee
from crucible.screen.values import Match


def win(melee: Melee, profile: game_folder.Profile) -> Match:
    """Take the battle on the table into the game, let it run, and end it with a win."""
    _ = melee.screen()
    _ = melee.play()
    game_writes(profile, mark_in(profile), 1, 1, 2, 30, 0, 0)
    _ = melee.match()
    game_writes(profile, mark_in(profile), 0, 0, 1, 600, 0, 1)
    return melee.match()
