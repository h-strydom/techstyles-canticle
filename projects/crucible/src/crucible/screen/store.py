"""The Store as the screen asks for it."""

from crucible.civs import load as civs
from crucible.civs.origins import origins
from crucible.melee import glory
from crucible.melee.save import Save
from crucible.melee.unlock import held
from crucible.mixing.have import main_civ, owned
from crucible.screen import choose
from crucible.screen.values import CivCard, Glory, Offer, Shop, Topic, Upgrade


def _short(card: CivCard) -> CivCard:
    """Give the card with only the names of its unique technologies, as the price needs the room below."""
    topics = tuple(
        Topic(each.title, tuple(line.partition(" (")[0] for line in each.lines))
        if each.title == "Unique techs"
        else each
        for each in card.topics
    )
    return CivCard(card.name, card.art, card.about, topics)


def shop(save: Save, cost: int, said: str = "") -> Shop:
    """Give every civilization with what the player has toward it. `said` is told to the player once."""
    mine = owned(save.mixing)
    offers: list[Offer] = []
    for card in choose.choice().civs:
        have = held(save, card.name)
        yours = card.name in mine
        toward = cost if yours else have.toward(cost)
        region = origins()[card.name].region
        offers.append(Offer(_short(card), region, yours, have.own, have.region, toward, not yours and toward >= cost))
    first = next((each.card.name for each in offers if each.ready), main_civ(save.mixing))
    return Shop(tuple(offers), cost, sum(each.owned for each in offers), first, said)


def _action(save: Save, upgrade: glory.Upgrade, price: int | None) -> str:
    at = glory.level(save, upgrade)
    if price is None:
        return "Mastered" if upgrade.id in save.mastered else "At its highest"
    if at == upgrade.top:
        return "Master"
    return "Buy" if at == 0 else "Raise"


def _listed(groups: tuple[str, ...]) -> str:
    """Name what is in these groups of the data, one after the other."""
    found = civs.shipped().groups
    *first, last = (name for group in groups for name in found[group].names)
    return f"{', '.join(first)} and {last}"


def _spelled(*said: str) -> tuple[str, ...]:
    """Say once what is in each group that these words shorten, so that nobody has to guess."""
    notes = (
        ("Military Buildings", f"Military Buildings: {_listed(('military_buildings',))}"),
        (
            "all other buildings",
            f"All other buildings: every one but {_listed(('military_buildings', 'castles', 'towers', 'walls'))}",
        ),
    )
    return tuple(line for word, line in notes if any(word in each for each in said))


def _upgrade(save: Save, upgrade: glory.Upgrade, *, sample: bool) -> Upgrade:
    more = glory.earned(save).upgrades.get(upgrade.id, 0)
    at, price = glory.level(save, upgrade), glory.cost(save, upgrade, sample=sample)
    lock = "" if price is not None and price <= save.purse.get("glory", 0) else "Not enough Glory"
    mastery = upgrade.mastery
    if mastery and upgrade.id not in save.mastered and not glory.for_sale(mastery, sample=sample):
        mastery = None
    return Upgrade(
        upgrade.id,
        upgrade.name,
        upgrade.art,
        at,
        upgrade.top or 0,
        upgrade.said(at, more) if at or more or upgrade.base else "",
        upgrade.said(at + 1, more) if at != upgrade.top and price is not None else "",
        price or 0,
        _action(save, upgrade, price),
        lock if price is not None else "You have all of it",
        mastery.name if mastery else "",
        mastery.text if mastery else "",
        upgrade.every(),
        _spelled(upgrade.text, mastery.text if mastery else ""),
    )


def glory_store(save: Save, said: str = "", *, sample: bool = False) -> Glory:
    """Give what the store offers, as the player has it. `said` is told to him once."""
    offered = tuple(_upgrade(save, each, sample=sample) for each in glory.offered(save, sample=sample))
    return Glory(offered, save.purse.get("glory", 0), said)
