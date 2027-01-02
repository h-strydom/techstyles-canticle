"""Gives back all that a save has spent, and lets the player claim all feats and achievements once more.

What the battles paid stands in their records. An entry of the purse that the records do not explain keeps what is in
it: a save from before the records, or a prize that came as Shards.
"""

from dataclasses import replace

from crucible.feats import pay
from crucible.melee import crown
from crucible.melee.items import RARITIES
from crucible.melee.purse import paid_into
from crucible.melee.save import Save
from crucible.mixing.have import main_civ, owned
from crucible.mixing.model import Mixing


def _earned(save: Save) -> dict[str, int]:
    """Count what every battle has paid."""
    rewards = [each for battle in (*save.battles, *save.run_battles) for each in battle.paid if not each.item]
    return dict(paid_into(Save(), rewards).purse)


def _from_feats(save: Save) -> dict[str, int]:
    """Count what the claimed feats have paid, which is not in the purse until they are claimed again."""
    return dict(paid_into(Save(), pay.paid(save)).purse)


def _crowns(save: Save) -> int:
    """Count the Crowns that stand in the Crown Shop."""
    return sum(sum(each.prices[: crown.level(save, each.id)]) for each in crown.upgrades().values())


def _as_drawn(save: Save) -> dict[str, str]:
    """Give each item the best rarity that it was drawn at, as the Shards that improved it come back."""
    found = dict(save.owned)
    drawn: dict[str, str] = {}
    for each in save.items:
        if each.id in found and RARITIES.index(each.rarity) >= RARITIES.index(drawn.get(each.id, RARITIES[0])):
            drawn[each.id] = each.rarity
    return {**found, **drawn}


def _first_civ(save: Save) -> str:
    """Name the civilization that the save began with, as far as its first battle tells."""
    first = save.battles[0].taken.civ if save.battles else ""
    return first if first in owned(save.mixing) else main_civ(save.mixing)


def recalculated(save: Save) -> Save:
    """Take back what was bought, and leave the claiming and the buying to the player.

    The battles, the items, Potential and the runs stay.
    """
    held = {**save.purse, "glory": save.purse.get("glory", 0) + crown.spent(save)}
    held["crowns"] = held.get("crowns", 0) + _crowns(save)
    won, feats = _earned(save), _from_feats(save)
    purse = {each: max(won.get(each, 0), held.get(each, 0) - feats.get(each, 0)) for each in {**won, **held}}
    civ = _first_civ(save)
    return replace(
        save,
        purse={name: amount for name, amount in purse.items() if amount},
        owned=_as_drawn(save),
        upgrades={},
        mastered=(),
        refunded=0,
        mixing=Mixing(civ=civ, main=civ, beaten=save.mixing.beaten),
        feats_paid={},
        accepted=(),
    )
