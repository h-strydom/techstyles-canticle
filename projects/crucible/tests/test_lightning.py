"""Lightning: everybody gathers, builds, trains and researches faster, in three steps."""

import json
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import PRICES, battle

from crucible.civs.load import BadDataError
from crucible.melee import pool
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Chosen, Setup
from crucible.melee.roll import roll
from crucible.screen.board import Cards

OFFERED = pool.offered(pool.load(), Path(__file__).parents[3])


@pytest.mark.parametrize(("step", "factor", "said"), [(1, 1.25, "+25%"), (2, 1.5, "+50%"), (3, 2.0, "+100%")])
def test_each_step_is_as_fast_as_its_card_says_for_everybody(step: int, factor: float, said: str) -> None:
    lightning = Chosen("lightning", "Lightning", step, 0)
    found = replace(battle(), enemies=(replace(battle().enemies[0], civ="Franks", curses=()),), boons=())
    found = replace(found, globals=(lightning,))
    for player in battle_of(found, OFFERED, 1).players:
        speeds = [each.value for each in player.effects if each.stat == "work_rate" and "Town Center" in each.on]
        assert speeds == [factor]
    (card,) = Cards(OFFERED, PRICES).board(found).globals
    assert card.medal == step
    assert card.text.startswith(said)


def test_gold_is_rolled_less_often_than_bronze() -> None:
    rolled = (roll(OFFERED, PRICES, Setup(n, "hard")) for n in range(600))
    steps = Counter(each.level for found in rolled for each in found.globals if each.id == "lightning")
    assert steps[1] > steps[2] > steps[3] > 0


def test_a_step_without_words_is_refused(tmp_path: Path) -> None:
    file = tmp_path / "pool.json"
    steps = {"id": "x", "name": "X", "kind": "global", "points": 0, "steps": [2]}
    _ = file.write_text(json.dumps({"test": True, "enemies": [], "modifiers": [steps]}), encoding="utf-8")
    with pytest.raises(BadDataError):
        _ = pool.load(file)
