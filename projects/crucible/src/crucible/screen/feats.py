"""The Feats page: each feat that the player can work on, one for each civilisation he can play or has won with, and
the achievements.
"""

from crucible.achievements.book import Achievement, achievements
from crucible.achievements.buffs import given
from crucible.achievements.held import held, usable
from crucible.feats.book import BOOK, Book
from crucible.feats.counts import civ_wins
from crucible.feats.pay import Standing, standing
from crucible.melee import glory
from crucible.melee.save import Save
from crucible.screen.board import art
from crucible.screen.values import FeatCard, FeatsPage, GoalCard


def _open(counts: str, save: Save) -> bool:
    """Say whether the player can work on a number. Nothing is shown before one can act on it (the owner)."""
    if counts in ("runs_started", "runs_finished"):
        return save.run is not None or save.runs_started > 0
    return counts != "items" or bool(save.owned)


def _card(found: Standing, book: Book) -> FeatCard:
    feat = found.feat
    need, pays = found.need, found.pays.amount if found.pays else 0
    if found.due:
        need = found.due[-1]
        pays = sum(book.reward(feat, feat.steps.index(each)).amount for each in found.due)
    return FeatCard(
        id=feat.id,
        name=feat.name,
        art=art(feat.civ) if feat.civ else feat.art,
        text=feat.says(need),
        have=found.have,
        need=need,
        reached=found.reached,
        levels=len(feat.steps),
        sign="shard" if feat.civ else "glory",
        pays=pays,
        due=bool(found.due),
    )


def _proven(upgrade: str) -> bool:
    return bool(glory.upgrades()[upgrade].seen)


def _goal(one: Achievement, done: bool) -> GoalCard:
    acts = bool(one.buff.upgrades or one.buff.effects)
    waits = done and acts and not given(one, _proven)
    return GoalCard(one.name, one.art, one.tier, one.text, one.says, done, waits)


def _goals(save: Save, seen: frozenset[str]) -> tuple[GoalCard, ...]:
    """Give the achievements that are done, and those that can be worked on."""
    mine = {one.id for one in held(save, seen)}
    runs = _open("runs_started", save)
    return tuple(
        _goal(one, one.id in mine)
        for one in achievements()
        if one.id in mine or (usable(one, seen) and (runs or not one.run))
    )


def page(save: Save, book: Book = BOOK) -> FeatsPage:
    """Give the page. The civilisations that were won with come first, the most wins before."""
    every = standing(save, sorted({save.mixing.civ, *civ_wins(save)}), book)
    feats = (each for each in every if not each.feat.civ and _open(each.feat.counts, save))
    by_civ = sorted((each for each in every if each.feat.civ), key=lambda each: (-each.have, each.feat.civ))
    return FeatsPage(
        tuple(_card(each, book) for each in feats),
        tuple(_card(each, book) for each in by_civ),
        _goals(save, book.seen),
    )
