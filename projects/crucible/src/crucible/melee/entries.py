"""Which entries the menus of a save have: one is there once there is something to do in it, and then stays.

All of it follows from what the save has recorded, so a save from before shows what it already earned. A purse keeps
a name that was ever paid into it, also at 0. No page that is not built has an entry here, and the screens keep the
order of them.
"""

from crucible.melee.glory import offered
from crucible.melee.save import Save
from crucible.mixing.have import owned

YOUR_CIVS, STORE, CIVILISATIONS, GLORY, HISTORY = "your_civs", "store", "civilisations", "glory", "history"
ITEMS, FEATS = "items", "feats"
ALL = (YOUR_CIVS, ITEMS, STORE, CIVILISATIONS, GLORY, FEATS, HISTORY)


def entries(save: Save, *, sample: bool = False) -> tuple[str, ...]:
    """Give the entries of a save. With made-up data Your Civs has every civilization to try."""
    glory = "glory" in save.purse or bool(save.upgrades)
    shards = bool(save.mixing.unlocked) or any(name.startswith(("shards:", "region:")) for name in save.purse)
    there = {
        YOUR_CIVS: sample or len(owned(save.mixing)) > 1,
        ITEMS: bool(save.owned),
        STORE: shards or (glory and bool(offered(save, sample=sample))),
        CIVILISATIONS: shards,
        GLORY: glory and bool(offered(save, sample=sample)),
        FEATS: bool(save.battles),
        HISTORY: bool(save.battles),
    }
    return tuple(name for name in ALL if there[name])
