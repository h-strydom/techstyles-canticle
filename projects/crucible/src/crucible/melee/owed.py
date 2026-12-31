"""Draw the items that are owed: those that 1214 paid as "An item", before there was a list of items.

Such an item has a seed, a difficulty and a Potential, and no `id`. It stays so until there is an item to give.
"""

from dataclasses import replace

from crucible.melee import items
from crucible.melee.items import Item
from crucible.melee.model import Item as Drawn
from crucible.melee.pay import Reward
from crucible.melee.progress import which
from crucible.melee.save import Save


def _named(paid: tuple[Reward, ...], owed: Drawn, drawn: Drawn) -> tuple[Reward, ...]:
    """Give what a battle paid, with the drawn item where the owed one stood."""
    return tuple(replace(each, item=drawn) if each.item == owed else each for each in paid)


def draw_owed(save: Save, offered: tuple[Item, ...]) -> Save:
    """Draw each owed item that can be drawn now, as a sure draw: it was promised to be an item, never Shards.

    It is written where the save names it, among the items and in what its battle paid, so it is drawn only once.
    """
    if len(offered) < items.load().rules.owed_from:  # sure draws would pile onto the few
        return save
    held, battles = list(save.items), list(save.battles)
    for place, owed in enumerate(held):
        if owed.id:
            continue
        rewards, owned = which(save, [Reward("item", 1, item=owed, sure=True)], offered)
        drawn = rewards[0].item
        if drawn is None:  # nothing that is offered can take it: it stays owed
            continue
        held[place], save = drawn, replace(save, owned=owned)
        battles = [replace(battle, paid=_named(battle.paid, owed, drawn)) for battle in battles]
    return replace(save, items=tuple(held), battles=tuple(battles))


def came(before: Save, after: Save) -> tuple[Reward, ...]:
    """Give the items that the draw brought, as a battle pays them."""
    drawn = zip(before.items, after.items, strict=True)
    return tuple(Reward("item", 1, item=new) for old, new in drawn if old != new)
