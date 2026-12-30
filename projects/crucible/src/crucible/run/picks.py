"""The pick of one of three after a win: Boons and pieces that the game can be given, for this run only."""

import random
from dataclasses import replace

from crucible.melee.curses import chosen
from crucible.melee.model import Kind, Rolled
from crucible.mixing.deals import deal as deal_pieces
from crucible.mixing.model import Deal, Mix, Mixing, Swap
from crucible.mixing.places import standing
from crucible.mixing.preview import preview
from crucible.run.model import Card, Run
from crucible.run.rules import Rules


def _base(rules: Rules, mixing: Mixing, deal: Deal, rng: random.Random) -> str:
    """Name the slot that a piece goes into, or nothing if none takes it."""
    assert rules.stock  # only a stock deals pieces
    places = standing(rules.stock, rules.mixing, mixing, mixing.mixes[mixing.current])
    if here := next((each.own.key for each in places if each.piece.key == deal.piece), ""):
        return here
    taken = {swap.base for swap in mixing.mixes[mixing.current].swaps}
    fit = [
        each.own.key
        for each in places
        if not each.held
        and each.own.key not in taken
        and not preview(rules.stock, rules.mixing, mixing, each.own.key, deal).refused
    ]
    return rng.choice(fit) if fit else ""


def _pieces(rules: Rules, run: Run, rng: random.Random) -> list[Card]:
    if rules.stock is None or not run.mixing.mixes:
        return []
    mix = run.mixing.mixes[run.mixing.current]
    found: list[Card] = []
    # The mixing of a save has one seed for good, so the deals of a run are seeded with the run's own.
    for deal in deal_pieces(rules.stock, rules.mixing, replace(run.mixing, seed=run.seed), mix, run.stage):
        if base := _base(rules, run.mixing, deal, rng):
            found.append(Card(piece=deal.piece, version=deal.version, base=base))
    return found


def cards(rules: Rules, run: Run) -> tuple[Card, ...]:
    """Deal the cards after a win. One is a Boon when there is one, as a Boon never takes a piece of yours away."""
    rng = random.Random(f"{run.seed}:cards:{run.stage}")
    had = {card.boon.id for card in run.picks if card.boon}
    later = run.battles[run.stage :]
    have = {m.id: sum(any(b.id == m.id for b in each.boons) for each in later) for m in rules.pool.modifiers}
    free = [m for m in rules.pool.modifiers if m.kind is Kind.BOON and m.id not in had and have[m.id] < len(later)]
    rng.shuffle(free)
    boons = [Card(boon=chosen(m)) for m in sorted(free, key=lambda m: have[m.id])]
    pieces = _pieces(rules, run, rng)
    rng.shuffle(pieces)
    return tuple((boons[:1] + pieces + boons[1:])[: rules.run.cards])


def taken(mixing: Mixing, card: Card) -> Mixing:
    """Put the piece of a card into your civilization of this run."""
    mix: Mix = mixing.mixes[mixing.current]
    swaps = tuple(each for each in mix.swaps if each.base != card.base)
    if card.piece != card.base:
        swaps = (*swaps, Swap(card.base, card.piece))
    mixes = tuple(replace(each, swaps=swaps) if n == mixing.current else each for n, each in enumerate(mixing.mixes))
    return replace(mixing, mixes=mixes, owned={**mixing.owned, card.piece: card.version})


def with_boons(battle: Rolled, run: Run) -> Rolled:
    """Add the Boons that were picked to those of the card, none twice."""
    had = {each.id for each in battle.boons}
    more = tuple(card.boon for card in run.picks if card.boon and card.boon.id not in had)
    return replace(battle, boons=(*battle.boons, *more))
