"""Goals and the difficulty that was played, in the rules of the Grand Melee."""

from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import LIVE, POOL, PRICES, battle

from crucible.civs.model import Proof
from crucible.melee import pool, progress, save_file
from crucible.melee.model import Setup
from crucible.melee.pool import Aim, Opponent, Pool
from crucible.melee.roll import roll
from crucible.melee.save import Save
from crucible.melee.worth import percent, worth
from crucible.screen import result


def test_a_goal_without_a_match_that_showed_it_is_not_offered(tmp_path: Path) -> None:
    unseen = replace(LIVE, goals=(Aim("king"), Aim("raze")))
    assert not pool.offered(unseen, tmp_path).goals


def test_the_goals_that_were_seen_are_rolled_beside_conquer() -> None:
    seen = replace(POOL, goals=(Aim("king"), Aim("raze")))
    assert {roll(seen, PRICES, Setup(n, "hard")).goal for n in range(40)} == {"conquer", "king", "raze"}


def test_a_goal_that_an_enemy_was_not_seen_with_is_not_rolled() -> None:
    blind = tuple(replace(each, seen={k: v for k, v in each.seen.items() if k != "king"}) for each in POOL.opponents)
    found = replace(POOL, opponents=blind, goals=(Aim("king"), Aim("raze")))
    assert {roll(found, PRICES, Setup(n, "hard")).goal for n in range(40)} == {"conquer", "raze"}


def test_an_offered_enemy_keeps_only_the_goals_that_a_match_showed(tmp_path: Path) -> None:
    _ = (tmp_path / "r.md").write_text("match 1\n", encoding="utf-8")
    proof = Proof("r.md", "match 1", "")
    given = Pool((Opponent("Franks", proof, {"king": proof, "raze": proof}),), goals=(Aim("king", proof), Aim("raze")))
    found = pool.offered(given, tmp_path)
    assert [list(each.seen) for each in found.opponents] == [["king"]]
    assert [each.id for each in found.goals] == ["king"]


@pytest.mark.parametrize("goal", ["king", "raze"])
def test_a_goal_that_ends_sooner_pays_less(goal: str) -> None:
    easier = replace(battle(), goal=goal)
    assert worth(easier, PRICES) < worth(battle(), PRICES)


def test_a_hundred_percent_is_a_duel_on_hard() -> None:
    plain = battle()
    duel = replace(plain, enemies=(replace(plain.enemies[0], curses=()),), globals=(), boons=(), ally=None)
    assert percent(replace(duel, difficulty="hard", goal="conquer"), PRICES) == 100
    assert percent(replace(duel, difficulty="moderate", goal="conquer"), PRICES) < 100


def test_the_save_keeps_the_goal(tmp_path: Path) -> None:
    held = Save(rolls=1, current=replace(battle(), goal="raze"))
    save_file.write(held, tmp_path / "save.json")
    assert save_file.read(tmp_path / "save.json").save == held


@pytest.mark.parametrize(("played", "opens"), [("easiest", 0), ("hard", 2), ("", 2)])
def test_the_pay_follows_the_difficulty_that_was_played(played: str, opens: int) -> None:
    held = progress.start(Save(rolls=1, current=battle(difficulty="hard")))
    after, rewards = progress.settle(held, progress.Result(held.mark, True, difficulty=played), PRICES)
    _, expected = progress.settle(held, progress.Result(held.mark, True, difficulty=played or "hard"), PRICES)
    assert (rewards, after.potential_max) == (expected, opens)


@pytest.mark.parametrize(("played", "said"), [("easiest", True), ("hard", False), ("", False), ("extreme", False)])
def test_a_result_says_why_it_pays_less_than_the_card(played: str, said: bool) -> None:
    held = progress.start(Save(rolls=1, current=battle(difficulty="hard")))
    after, rewards = progress.settle(held, progress.Result(held.mark, True, difficulty=played), PRICES)
    end = result.ended(held, after, rewards, None, sample=False, played=played)
    assert any("Easiest" in line and "Hard" in line for line in end.lines) is said


def test_regicide_comes_in_a_quarter_of_the_battles_as_in_the_old_crucible() -> None:
    seen = replace(POOL, goals=(Aim("king"), Aim("raze")))
    found = Counter(roll(seen, PRICES, Setup(n, "hard")).goal for n in range(800))
    assert 0.2 < found["king"] / 800 < 0.3
    assert found["conquer"] > found["king"] > found["raze"]
