"""The Danaans of Claiming Territory reach the Tool Age on Hard, and on no other level (the user, 2026-12-31)."""

import re
from collections import Counter
from functools import cache

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.opponents import script_of
from ror_missions.our_scripts import in_numbers
from ror_missions.settings import all_settings, rome_id

MISSION, DANAANS = "glory-of-greece-1", 3
HARD = "(difficulty <= 1)"
TOOL_AGE, BATTLE_AXE = 101, 63


@cache
def _rules(*, raised: bool) -> list[str]:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == MISSION)
    settings = all_settings()[MISSION][str(DANAANS)].copy()
    if not raised:
        _ = settings.pop("on_hard")
    text = re.sub(r";[^\n]*", "", script_of(load(mission), MISSION, DANAANS, settings))
    return [" ".join(rule.partition("\n)")[0].split()) for rule in text.split("(defrule")[1:]]


def _new() -> list[str]:
    return list((Counter(_rules(raised=True)) - Counter(_rules(raised=False))).elements())


def test_nothing_changes_below_hard() -> None:
    before, after = Counter(_rules(raised=False)), Counter(_rules(raised=True))
    changed = [*(before - after).elements(), *(after - before).elements()]
    assert changed
    assert all(HARD in rule for rule in changed)


def test_on_hard_they_reach_the_tool_age_and_train_those_who_shoot_on_top() -> None:
    actions = " ".join(rule.partition("=>")[2] for rule in _new())
    bowman, archery = rome_id("Bowman"), rome_id("Archery Range")
    for action in (f"research {TOOL_AGE}", f"research {BATTLE_AXE}", f"build {archery}", f"train {bowman}"):
        assert f"({action})" in actions


def test_one_who_shoots_is_trained_only_while_the_clubmen_are_complete() -> None:
    train = f"(train {rome_id('Bowman')})"
    (rule,) = (each for each in _new() if train in each.partition("=>")[2])
    assert in_numbers("up-compare-goal gl-count-1 g:>= gl-wanted-1") in rule
