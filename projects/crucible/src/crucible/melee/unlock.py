"""A further civilization for Shards: its own Shards are paid first, then those of its region.

Shards stand in the purse of the save: `shards:<civilization>`, and `region:<region>` for those that count for any
civilization of a region.
"""

from dataclasses import dataclass, replace

from crucible.civs.origins import origins
from crucible.melee.save import Save
from crucible.mixing.have import owned


class RefusedError(ValueError):
    """The civilization is not to be had. The text is for the player."""


@dataclass(frozen=True)
class Held:
    """The Shards that count for one civilization."""

    own: int
    region: int

    def toward(self, cost: int) -> int:
        """Say how much of the price is there."""
        return min(cost, self.own + self.region)


def held(save: Save, civ: str) -> Held:
    """Give the Shards that can pay for a civilization."""
    return Held(save.purse.get(f"shards:{civ}", 0), save.purse.get(f"region:{origins()[civ].region}", 0))


def unlock(save: Save, civ: str, cost: int) -> Save:
    """Pay for a civilization, and add it to those of the player.

    Raises:
        RefusedError: there is none of this name, it is the player's already, or the Shards do not reach.
    """
    if civ not in origins():
        raise RefusedError(f"There is no civilization of the name {civ}.")
    if civ in owned(save.mixing):
        raise RefusedError(f"The {civ} are yours already.")
    have = held(save, civ)
    if have.toward(cost) < cost:
        raise RefusedError(f"The {civ} need {cost - have.toward(cost)} more Shards.")
    own = min(have.own, cost)
    purse = {**save.purse, f"shards:{civ}": have.own - own}
    purse[f"region:{origins()[civ].region}"] = have.region - (cost - own)
    purse = {name: amount for name, amount in purse.items() if amount or name in save.purse}
    mixing = replace(save.mixing, unlocked=(*save.mixing.unlocked, civ))
    return replace(save, purse=purse, mixing=mixing)
