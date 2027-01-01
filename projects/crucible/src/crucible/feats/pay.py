"""Paying the steps of the feats, and saying how each feat stands.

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
    """A step that was paid."""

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


def paid(save: Save, book: Book = BOOK) -> Save:
    """Pay every step that is reached and was not paid. Without one, the save stays as it is."""
    wins = civ_wins(save)
    have = counted(save)
    marks = dict(save.feats_paid)
    rewards: list[Reward] = []
    for feat in book.every(wins):
        count = wins[feat.civ] if feat.civ else have[feat.counts]
        had = marks.get(feat.id, ())
        due = [(place, need) for place, need in enumerate(feat.steps) if need <= count and need not in had]
        if due:
            marks[feat.id] = tuple(sorted((*had, *(need for _, need in due))))
            rewards += [book.reward(feat, place) for place, _ in due]
    return replace(paid_into(save, rewards), feats_paid=marks) if rewards else save


def earned(before: Save, after: Save, book: Book = BOOK) -> tuple[Earned, ...]:
    """Give the steps that were paid between two states of a save, for the dialog at the end of a battle."""
    return tuple(
        Earned(feat, need, book.reward(feat, place))
        for feat in book.every(sorted(civ_wins(after)))
        for place, need in enumerate(feat.steps)
        if need in after.feats_paid.get(feat.id, ()) and need not in before.feats_paid.get(feat.id, ())
    )


def standing(save: Save, civs: Iterable[str] = (), book: Book = BOOK) -> tuple[Standing, ...]:
    """Say how every feat stands, and those of these civilizations."""
    wins = civ_wins(save)
    have = counted(save)
    found: list[Standing] = []
    for feat in book.every(civs):
        count = wins.get(feat.civ, 0) if feat.civ else have[feat.counts]
        reached = sum(need <= count for need in feat.steps)
        more = reached < len(feat.steps)
        pays = book.reward(feat, reached) if more else None
        found.append(Standing(feat, count, reached, feat.steps[reached] if more else feat.steps[-1], pays))
    return tuple(found)
