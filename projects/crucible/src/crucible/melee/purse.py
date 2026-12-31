"""What the player keeps of a reward."""

from dataclasses import replace

from crucible.melee.pay import Reward
from crucible.melee.save import Save


def paid_into(save: Save, rewards: list[Reward]) -> Save:
    """Put rewards into what the player keeps."""
    purse = dict(save.purse)
    for each in rewards:
        if each.item:
            continue
        name = f"{each.kind}:{each.civ}" if each.civ else each.kind
        purse[name] = purse.get(name, 0) + each.amount
    return replace(save, purse=purse, items=(*save.items, *(each.item for each in rewards if each.item)))
