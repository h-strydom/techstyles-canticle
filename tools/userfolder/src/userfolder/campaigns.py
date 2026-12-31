"""Tells the saved values of custom campaigns from those of the game's own, which nobody expects to lose.

Player.nfp names only the campaign. The installed game does not list all of its own, so a campaign counts as custom
only when a file of that name is found in the player's folder, and the name has not the form that the game gives its
campaigns. In doubt, nothing is taken.
"""

import re
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path

from userfolder.bank import Record
from userfolder.links import below, files
from userfolder.record import HOME

GAMES_OWN = re.compile(r"\d?[a-z]{0,5}cam\d+|coop\d+")  # Such as 3kcam1, aoecam2 and coop17.
# Where campaigns of the player can stand, also those that were cleared before.
PLACES = ("resources", "modes", "mods", HOME)


@dataclass(frozen=True)
class Sorted:
    """The saved values by whose campaign they are."""

    custom: tuple[Record, ...]
    official: tuple[Record, ...]
    unknown: tuple[Record, ...]  # No campaign of that name is found, so it may be either.


def _custom_names(profile: Path) -> set[str]:
    folders = filter(None, (below(profile, place) for place in PLACES))
    return {
        file.stem.casefold() for folder in folders for file in files(folder) if file.suffix.lower() == ".aoe2campaign"
    }


def sort(profile: Path, records: Collection[Record]) -> Sorted:
    """Sort the saved values.

    Args:
        profile: the player's folder, before anything is moved out of it.
        records: all that Player.nfp holds.

    Returns:
        Those of custom campaigns, of the game's own, and those that cannot be told.
    """
    custom = _custom_names(profile)
    official = tuple(each for each in records if GAMES_OWN.fullmatch(each.campaign.casefold()))
    others = [each for each in records if each not in official]
    return Sorted(
        tuple(each for each in others if each.campaign.casefold() in custom),
        official,
        tuple(each for each in others if each.campaign.casefold() not in custom),
    )
