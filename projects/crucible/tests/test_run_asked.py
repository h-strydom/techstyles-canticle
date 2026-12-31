"""One difficulty of the next battle: the page shows it, the dialog says it, and the run pays by it."""

from dataclasses import replace
from pathlib import Path

import pytest
from run_rules import opened
from test_run_screen import table

from crucible.melee.model import Chosen
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.save import Save
from crucible.run import progress
from crucible.run.wild import GREEDY
from crucible.screen.values import Match


def greedy(*, stage: int = 0, all_in: int = 0) -> Save:
    """Give a run on Hard whose player holds Greedy."""
    save = progress.set_difficulty(opened(), "hard")
    assert save.run
    picks = (Chosen(GREEDY, "Greedy", 1, 0),)
    return replace(save, run=replace(save.run, picks=picks, stage=stage, all_in=all_in))


def said(match: Match) -> str:
    return next(line for line in match.lines if "Set the difficulty" in line)


@pytest.mark.parametrize(("all_in", "name"), [(0, "hardest"), (1, "extreme")], ids=["greedy", "and All In"])
def test_the_page_and_the_dialog_name_the_same_step(tmp_path: Path, all_in: int, name: str) -> None:
    melee, run = table(tmp_path, greedy(all_in=all_in))
    assert run.page().difficulty == DIFFICULTIES.index(name)
    assert name.title() in said(run.play())
    assert name.title() in said(run.match())
    assert run.page().difficulty == DIFFICULTIES.index(name)
    _ = run.pretend("won")
    after = melee.kept().run
    assert after
    assert after.easiest == "hardest"  # the step of Greedy is what is paid; All In pays twice only when played


def test_before_the_start_the_step_shown_is_the_one_that_was_set(tmp_path: Path) -> None:
    melee, run = table(tmp_path, greedy())
    easier = DIFFICULTIES.index("hard")
    assert run.difficulty(easier).difficulty == easier
    assert run.difficulty(easier + 2).difficulty == easier + 2
    assert melee.kept().run
