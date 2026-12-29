"""No wave, landing or raid takes those who stand guard (#4316).

Seen in Greece 8: the Phalanx at the Wonder of Lydia were gone after a wave. `guards` was only a number that was held
back, and the wave picked the oldest soldiers, who are those who stand there from the start.
"""

import re

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.our_scripts import NUMBERS
from ror_missions.settings import all_settings

FLAG = NUMBERS["object-data-group-flag"]
GUARDED = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if (his.get("guards") or "raids" in his)
    and ("attack" in his or "landing" in his)
    and his.get("attack", {}).get("how") != "skirmish"
    and mission in MISSIONS
]
# A wave that goes after a stolen thing takes everybody.
PICKED = {"wave", "landing", "raid"}


@pytest.mark.parametrize(("mission", "number"), GUARDED)
def test_no_pick_takes_a_guard(mission: str, number: int) -> None:
    his = all_settings()[mission][str(number)]
    text = script_for(load(MISSIONS[mission]), mission, number)
    assert "(up-modify-group-flag 1 c: guard)" in text
    spared, picks = False, 0
    for action in (line.strip() for rule in rules(text) for line in rule.partition("=>")[2].splitlines()):
        if action == "(up-full-reset-search)":
            spared = False
        elif action in {
            f"(up-remove-objects 1 {FLAG} g:== gl-guard-mark)",
            f"(up-remove-objects 1 {FLAG} > 0)",
            f"(up-remove-objects 1 {FLAG} != wave)",
        }:
            spared = True
        elif (made := re.match(r"\(up-create-group 0 0 c: (\w+)\)", action)) and made[1] in PICKED:
            if made[1] == "wave" and "follows" in his.get("attack", {}):
                continue
            assert spared, made[1]
            picks += 1
    assert picks


def test_guards_stand_at_the_wonder_and_are_made_up_for() -> None:
    mine = rules(script_for(load(MISSIONS["glory-of-greece-8"]), "glory-of-greece-8", 2))
    (chosen,) = (rule for rule in mine if "(up-create-group 0 0 c: guard)" in rule)
    assert "(up-compare-goal gl-watch-lack > 0)" in chosen
    assert "up-set-target-point gl-watch-x" in chosen
    assert any("(up-modify-goal gl-ready g:- gl-watch-lack)" in rule for rule in mine)
