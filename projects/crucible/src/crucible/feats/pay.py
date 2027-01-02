"""Paying the steps of the feats when the player claims them, and saying how each feat stands.

The steps that were paid stand in the save beside the purse, so both are written in one piece and no restart or
import can part them.
"""

from collections.abc import Iterable
from dataclasses import dataclass, replace

from crucible.feats.book import BOOK, Book, Feat
from crucible.feats.counts import civ_wins, counted
from crucible.melee.pay import Reward
from crucible.melee.purse import paid_into
from crucible.melee.save import Save


@dataclass(frozen=True)
class Earned:
    """A step that was reached, and what it pays once it is claimed."""

    feat: Feat
    need: int
    pay: Reward


@dataclass(frozen=True)
class Standing:
    """How one feat stands."""

    feat: Feat
    have: int
    reached: int  # steps
    need: int  # of the next step, or of the last when all are reached
    pays: Reward | None  # for the next step, none when all are reached
    due: tuple[int, ...] = ()  # the steps that are reached and wait to be claimed


def _due(save: Save, feat: Feat, have: int) -> tuple[int, ...]:
    """Give the steps of a feat that are reached and not paid."""
    had = save.feats_paid.get(feat.id, ())
    return tuple(need for need in feat.steps if need <= have and need not in had)


def _pays(feat: Feat, steps: Iterable[int], book: Book) -> list[Reward]:
    return [book.reward(feat, feat.steps.index(need)) for need in steps]


def claim(save: Save, feat_id: str, book: Book = BOOK) -> Save:
    """Pay every step of a feat that is reached and was not paid. Without one, the save stays as it is."""
    for each in standing(save, sorted(civ_wins(save)), book):
        if each.feat.id == feat_id and each.due:
            marks = tuple(sorted((*save.feats_paid.get(feat_id, ()), *each.due)))
            rewards = _pays(each.feat, each.due, book)
            return replace(paid_into(save, rewards), feats_paid={**save.feats_paid, feat_id: marks})
    return save


def paid(save: Save, book: Book = BOOK) -> list[Reward]:
    """Give what the claimed steps have paid. One that the list no longer has is left out."""
    every = (feat for feat in book.every(sorted(civ_wins(save))) if feat.id in save.feats_paid)
    return [
        each for feat in every for each in _pays(feat, (n for n in feat.steps if n in save.feats_paid[feat.id]), book)
    ]


def waiting(save: Save, book: Book = BOOK) -> int:
    """Count the feats that have a reward to claim."""
    return sum(bool(each.due) for each in standing(save, sorted(civ_wins(save)), book))


def earned(before: Save, after: Save, book: Book = BOOK) -> tuple[Earned, ...]:
    """Give the steps that were reached between two states of a save, for the dialog at the end of a battle."""
    was = {each.feat.id: each.due for each in standing(before, sorted(civ_wins(before)), book)}
    return tuple(
        Earned(each.feat, need, pay)
        for each in standing(after, sorted(civ_wins(after)), book)
        for need, pay in zip(each.due, _pays(each.feat, each.due, book), strict=True)
        if need not in was.get(each.feat.id, ())
    )


def standing(save: Save, civs: Iterable[str] = (), book: Book = BOOK) -> tuple[Standing, ...]:
    """Say how every feat stands, and those of these civilizations."""
    wins = civ_wins(save)
    have = counted(save)
    found: list[Standing] = []
    for feat in (each for each in book.every(civs) if each.steps):
        count = wins.get(feat.civ, 0) if feat.civ else have[feat.counts]
        reached = sum(need <= count for need in feat.steps)
        more = reached < len(feat.steps)
        pays = book.reward(feat, reached) if more else None
        found.append(
            Standing(
                feat, count, reached, feat.steps[reached] if more else feat.steps[-1], pays, _due(save, feat, count)
            )
        )
    return tuple(found)
