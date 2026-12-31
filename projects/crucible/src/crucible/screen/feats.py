"""The Feats page: each feat that the player can work on, and one for each civilisation he can play or has won with."""

from crucible.feats.book import BOOK, Book
from crucible.feats.counts import civ_wins
from crucible.feats.pay import Standing, standing
from crucible.melee.save import Save
from crucible.screen.board import art
from crucible.screen.values import FeatCard, FeatsPage


def _open(counts: str, save: Save) -> bool:
    """Say whether the player can work on a number. Nothing is shown before one can act on it (the owner)."""
    if counts in ("runs_started", "runs_finished"):
        return save.run is not None or save.runs_started > 0
    return counts != "items" or bool(save.owned)


def _card(found: Standing) -> FeatCard:
    feat = found.feat
    return FeatCard(
        name=feat.name,
        art=art(feat.civ) if feat.civ else feat.art,
        text=feat.says(found.need),
        have=found.have,
        need=found.need,
        reached=found.reached,
        levels=len(feat.steps),
        sign="shard" if feat.civ else "glory",
        pays=found.pays.amount if found.pays else 0,
    )


def page(save: Save, book: Book = BOOK) -> FeatsPage:
    """Give the page. The civilisations that were won with come first, the most wins before."""
    every = standing(save, sorted({save.mixing.civ, *civ_wins(save)}), book)
    feats = (each for each in every if not each.feat.civ and _open(each.feat.counts, save))
    by_civ = sorted((each for each in every if each.feat.civ), key=lambda each: (-each.have, each.feat.civ))
    return FeatsPage(tuple(map(_card, feats)), tuple(map(_card, by_civ)))
