"""The map that reads the mark of a group on a man: each of its four scripts does one thing to him, then reads."""

import re

from ror_missions.our_scripts import NUMBERS
from ror_missions.suite.maps import built
from ror_missions.suite.mark import MARK

ADD, REMOVE = "(up-modify-group-flag 1 c: squad)", "(up-modify-group-flag 0 c: squad)"


def _scripts() -> list[str]:
    players = built(MARK).scenario.player_manager.players[1:]
    return [str(player.ai_script) for player in players if "gl-step" in str(player.ai_script)]


def test_each_script_does_its_one_thing_to_the_man() -> None:
    never, marked, taken_off, anew = _scripts()
    assert ADD not in never
    assert REMOVE not in never
    assert [ADD in each for each in (marked, taken_off, anew)] == [True, True, True]
    assert [REMOVE in each for each in (marked, taken_off, anew)] == [False, True, False]
    assert anew.count("(up-create-group 0 0 c: squad)") == 2


def test_each_script_reads_the_mark_says_it_and_sends_its_own_signals() -> None:
    read = f"(up-get-object-data {NUMBERS['object-data-group-flag']} gl-value)"
    signals = list[str]()
    for text, expected in zip(_scripts(), (-2, 5, -2, 5), strict=True):
        assert read in text
        assert 'reads %d" g: gl-value)' in text
        assert f"(defconst expected {expected})" not in text  # The number stands in the rules.
        assert f"(up-compare-goal gl-value c:== {expected})" in text
        signals += re.findall(r"\(set-signal (\d+)\)", text)
    assert len(set(signals)) == 8


def test_the_map_expects_what_the_game_said() -> None:
    """One run of the map: left out of his group, made anew, a man still read 5."""
    assert "(up-compare-goal gl-value c:== 5)" in _scripts()[3]
