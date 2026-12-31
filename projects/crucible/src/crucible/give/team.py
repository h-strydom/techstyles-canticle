"""Hands what is for the whole team to the allies of the one who has it.

A team bonus of a real civilization is the game's own matter. This is for what only the script gives: the team part of
a unique technology. As the game does it with those, two allies who both have one both count. Teams are locked in a
battle, so who is an ally does not change.
"""

from collections.abc import Mapping, Sequence
from dataclasses import replace

from crucible.give.model import Change, Command


def shared(gifts: Mapping[int, Sequence[Command]], teams: Sequence[int]) -> dict[int, list[Command]]:
    """Add to the commands of each player those that his allies share. `teams[n - 1]` is the team of player n."""
    found = {player: list(all_of_his) for player, all_of_his in gifts.items()}
    for owner, all_of_his in gifts.items():
        ours = [n for n, team in enumerate(teams, start=1) if team == teams[owner - 1] and n != owner]
        for command in all_of_his:
            if not (isinstance(command, Change) and command.shared):
                continue
            for ally in ours:
                found.setdefault(ally, []).append(replace(command, shared=False, of=owner))
    return found
