"""The bonus for a taken King: where it is offered, and what it pays after the battle."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import LIVE, PRICES, battle

from crucible.civs.model import Proof
from crucible.feats import book
from crucible.king import KingBonus
from crucible.melee import pool, progress, save_file
from crucible.melee.battle_of import battle_of
from crucible.melee.fought import Taken
from crucible.melee.model import Rolled, Side
from crucible.melee.save import Save
from crucible.report import Tally
from crucible.report_numbers import KILLER
from crucible.screen import result

BONUS = KingBonus(stock=True, trickle=10, room=10, line=True, draws=1)
FFA = replace(battle(enemies=3, side=Side.APART), goal="king")


@pytest.mark.parametrize(
    ("rolled", "given"),
    [(FFA, BONUS), (replace(FFA, side=Side.ALONE), KingBonus()), (replace(FFA, goal="conquer"), KingBonus())],
    ids=["a free for all for the King", "sides", "another goal"],
)
def test_the_bonus_is_for_a_free_for_all_for_the_king(rolled: Rolled, given: KingBonus) -> None:
    rolled = replace(
        rolled,
        enemies=tuple(replace(e, civ=c) for e, c in zip(rolled.enemies, ("Franks", "Goths", "Huns"), strict=True)),
    )
    assert battle_of(rolled, replace(LIVE, king_bonus=BONUS), 1).king_bonus == given
    assert battle_of(rolled, replace(LIVE, king_bonus=None), 1).king_bonus == KingBonus()


def test_the_shipped_bonus_is_on_but_offered_only_once_a_match_showed_it(tmp_path: Path) -> None:
    shipped = pool.load()
    assert shipped.king_bonus
    assert shipped.king_bonus != KingBonus()
    assert pool.offered(shipped, Path(__file__).parents[3]).king_bonus is None or shipped.king_proof
    _ = (tmp_path / "results.md").write_text("match one\n", encoding="utf-8")
    seen = replace(shipped, king_proof=Proof("results.md", "match one", ""))
    assert pool.offered(seen, tmp_path).king_bonus == shipped.king_bonus


def settled(killed_by: tuple[int, int, int], *, draws: int = 1) -> tuple[Save, list[int]]:
    """Play the free for all with these killers of the three Kings, and give who paid each draw."""
    save = replace(Save(), current=FFA)
    save = replace(progress.start(save), playing_as=Taken("Britons", king_draws=draws))
    players = (Tally(), *(Tally({"king_killed_by": by}) for by in killed_by))
    result = progress.Result(save.mark, won=False, defeated=(True, True, True), players=players)
    after, rewards = progress.settle(save, result, PRICES)
    return after, sorted(each.by for each in rewards if each.by is not None)


def test_a_king_that_you_killed_pays_a_second_draw() -> None:
    assert settled((3, 1, 0))[1] == [0, 1, 1, 2]
    assert settled((3, 1, 0), draws=0)[1] == [0, 1, 2]  # the battle had no bonus


def test_what_the_battle_had_stays_in_the_file(tmp_path: Path) -> None:
    after, _ = settled((1, 1, 1))
    save_file.write(after, tmp_path / "save")
    assert save_file.read(tmp_path / "save").save == after


@pytest.mark.parametrize(("draws", "said"), [(1, True), (0, False)], ids=["a bonus", "none"])
def test_a_king_for_whom_nobody_is_named_is_said_when_his_bonus_goes_to_nobody(*, draws: int, said: bool) -> None:
    civs = ("Franks", "Goths", "Huns")
    enemies = tuple(replace(e, civ=c) for e, c in zip(FFA.enemies, civs, strict=True))
    before = progress.start(replace(Save(), current=replace(FFA, enemies=enemies)))
    before = replace(before, playing_as=Taken("Britons", king_draws=draws))
    players = (Tally(), *(Tally({"king_killed_by": by}) for by in (1, 0, 1)))
    found = progress.Result(before.mark, won=False, defeated=(True, True, True), players=players)
    after, rewards = progress.settle(before, found, PRICES)
    lines = result.ended(before, after, rewards, None, sample=False).lines
    assert any("Goths" in line for line in lines) is said


def test_the_match_of_the_kings_turns_the_bonus_on_and_counts_who_killed_one() -> None:
    repository = Path(__file__).parents[3]
    assert pool.offered(pool.load(), repository).king_bonus == pool.load().king_bonus
    assert KILLER in book.load(repository=repository).seen
