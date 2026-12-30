"""The Store as the screen asks for it."""

from crucible.civs.origins import origins
from crucible.melee.save import Save
from crucible.melee.unlock import held
from crucible.mixing.have import main_civ, owned
from crucible.screen import choose
from crucible.screen.values import CivCard, Offer, Shop, Topic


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
