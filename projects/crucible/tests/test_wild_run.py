"""Greedy and Trade-In: the two wild boons that change the run and not the battle."""

from dataclasses import replace
from pathlib import Path

from run_rules import RULES, opened

from crucible.melee import save_file
from crucible.melee.model import Chosen
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.run import progress


def _card(name: str) -> Chosen:
    return Chosen(name, name, 1, 1)


def _holding(*picks: str, cards: tuple[str, ...] = ()) -> Save:
    save = progress.play(opened(), RULES)
    assert save.run
    run = replace(save.run, picks=tuple(map(_card, picks)), cards=tuple(map(_card, cards)))
    return replace(save, run=run)


def _won(save: Save, difficulty: str = "") -> Save:
    assert save.run
    found, _ = progress.settle(save, Result(save.run.mark, won=True, difficulty=difficulty), RULES)
    return found


def test_greedy_gives_two_picks_after_every_win() -> None:
    save = _won(_holding("greedy"))
    assert save.run
    assert (len(save.run.cards), save.run.more) == (3, 1)
    first = save.run.cards
    save = progress.pick(save, 1, 0, RULES)
    assert save.run
    assert (len(save.run.cards), save.run.more) == (3, 0)
    assert first[0].id not in {each.id for each in save.run.cards}
    save = progress.pick(save, 1, 0, RULES)
    assert save.run
    assert (save.run.cards, len(save.run.picks)) == ((), 3)


def test_greedy_makes_every_battle_left_one_step_harder() -> None:
    plain, greedy = _holding(), _holding("greedy")
    for save, steps in ((plain, 0), (greedy, 1)):
        assert save.run
        battle, _, _ = progress.as_played(save, RULES)
        assert DIFFICULTIES.index(battle.difficulty) == DIFFICULTIES.index(save.run.battles[0].difficulty) + steps
        assert "greedy" not in {each.id for each in battle.boons}


def test_trade_in_takes_one_boon_and_gives_three_picks() -> None:
    save = _holding("giants", "paper_army", cards=("trade_in",))
    save = progress.pick(save, 0, 0, RULES)
    assert save.run
    (lost,) = save.run.gone
    held = {each.id for each in save.run.picks}
    assert lost in ("giants", "paper_army")
    assert held == {"giants", "paper_army", "trade_in"} - {lost}
    for left in (2, 1, 0):
        assert save.run
        assert (len(save.run.cards), save.run.more) == (3, left)
        assert lost not in {each.id for each in save.run.cards}
        save = progress.pick(save, 0, 0, RULES)
    assert save.run
    assert (save.run.cards, len(save.run.picks)) == ((), 5)


def test_what_was_lost_and_what_still_follows_stay_in_the_save(tmp_path: Path) -> None:
    save = progress.pick(_holding("giants", cards=("trade_in",)), 0, 0, RULES)
    save_file.write(save, tmp_path / "save.json")
    assert save_file.read(tmp_path / "save.json").save == save
