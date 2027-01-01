"""The items as their page shows them: the best first, and behind them those that were not found."""

from crucible.melee import items
from crucible.melee.items import Item, Line, Listed
from crucible.melee.save import Save
from crucible.screen.values import ItemCard, ItemsPage, ItemTab

TABS = (("army", "Army"), ("realm", "Town and realm"), ("unique", "Uniques"))


def _said(line: Line, step: int) -> str:
    return line.says.replace("{}", str(line.values[step]))


def _amount(line: Line, step: int) -> str:
    """Give the number of a step as its text leads with it, such as "+4", "-12%" or "+2"."""
    return line.says.split()[0].replace("{}", str(line.values[step]))


def _range(line: Line) -> str:
    """Say from how much to how much an item gives, for one that was not found."""
    rest = line.says.split(maxsplit=1)[1]
    low, high = _amount(line, 0), _amount(line, -1)
    return f"{low if low == high else f'{low} to {high}'} {rest}"


def _next(item: Item, rarity: str, more: str) -> str:
    """Say what improving brings: the number of the main line, and a line that comes new."""
    had = [line for line, _ in items.lines_at(item, rarity)]
    gained = [_said(line, step) for line, step in items.lines_at(item, more) if line not in had]
    return ", and ".join([f"As {more.title()}: {_amount(item.main, items.LINES[more])}", *gained])


def _card(catalogue: Listed, item: Item, save: Save, *, given: bool) -> ItemCard:
    rarity = save.owned.get(item.id, "")
    step = items.LINES[rarity] if rarity and not item.unique else 0
    more = items.next_rarity(item, rarity)
    price = catalogue.rules.improve[more] if more else 0
    if item.unique:
        main, word = item.main.says, "Unique"
    else:
        main = _said(item.main, step) if rarity else _range(item.main)
        word = rarity.title()
    return ItemCard(
        id=item.id,
        name=item.name,
        group=item.group,
        rarity=rarity,
        word=word if rarity else "Not found yet",
        type=item.type,
        main=main,
        costs=item.costs,
        lines=tuple(_said(line, at) for line, at in items.lines_at(item, rarity)) if rarity else (),
        next=_next(item, rarity, more) if more else "",
        price=price,
        affordable=bool(more) and items.paid(save.purse, price) is not None,
        wearable=bool(rarity) and given,
        worn=item.id in save.worn,
    )


def page(catalogue: Listed, offered: tuple[Item, ...], save: Save) -> ItemsPage:
    """Give the page of the items that can be got, and of those that are owned."""
    known = {each.id for each in offered}
    listed = [each for each in catalogue.items if each.id in known or each.id in save.owned]
    best = sorted(listed, key=lambda each: -items.rank(save.owned.get(each.id, "")))
    found = {each.group for each in listed if each.id in save.owned}
    known_to_list = {each.id for each in listed}
    worn = [each for each in save.worn if each in save.owned and each in known_to_list][: catalogue.rules.slots]
    return ItemsPage(
        tabs=tuple(ItemTab(key, name) for key, name in TABS if key in found),
        cards=tuple(_card(catalogue, each, save, given=each.id in known) for each in best),
        slots=(*worn, *[""] * (catalogue.rules.slots - len(worn))),
    )
