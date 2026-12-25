from dataclasses import replace

import pytest
from invented_match import played

from first_tests import palisade
from first_tests.evidence import EvidenceError, Played


def match(speed: int, without: int = 0, rule: int = 10, gap: int = 4, missing: int = 0) -> Played:
    """24 rooms. In so many of each way a soldier is inside after 50 seconds."""
    inside = [
        (way, number < count)
        for way, count, rooms in ((0, without, 10), (1, rule, 10), (2, gap, 4))
        for number in range(rooms)
    ]
    rooms = [
        (
            "room",
            (
                number // 12,
                number % 12,
                0,
                way,
                0,
                1,
                missing if number == 3 else 0,
                50_000 if there else -1,
                40_000,
                way,
                1,
                10,
            ),
        )
        for number, (way, there) in enumerate(inside)
    ]
    return played(*rooms, ("done", (5000,)), speed=speed)


def four(**changes: int) -> list[Played]:
    return [match(speed, **changes) for speed in (2, 2, 8, 8)]


def test_help_is_needed_and_enough():
    assert palisade.judge(four()).outcome == "pass"
    assert palisade.judge(four(without=1, rule=9)).outcome == "pass"


def test_no_help_is_needed():
    verdict = palisade.judge(four(without=9))
    assert (verdict.outcome, verdict.why[:17]) == ("fail", "No help is needed")


def test_the_rule_is_not_enough():
    verdict = palisade.judge(four(rule=5))
    assert (verdict.outcome, verdict.why[:22]) == ("fail", "The rule is not enough")


def test_between_the_marks_nothing_is_decided():
    assert palisade.judge(four(rule=8)).outcome == "undecided"
    assert palisade.judge(four(without=2)).outcome == "undecided"


def test_the_speeds_are_never_added_up():
    """20 of 20 at one speed and 0 of 20 at the other is no rule that fails."""
    mixed = [match(2), match(2), match(8, rule=0), match(8, rule=0)]
    assert palisade.judge(mixed).outcome == "undecided"


def test_a_palisade_with_a_hole_does_not_count():
    broken = match(8, missing=1)
    assert "room 0/3" in str(palisade.why_left_out(broken))
    assert palisade.judge([*four()[:3], broken]).outcome == "undecided"
    assert palisade.judge_gap([*four()[:3], broken]).startswith("open")


def test_a_match_with_a_dead_soldier_does_not_count():
    whole = match(8)
    dead = tuple(
        replace(record, values=(*record.values[:-1], 9)) if record.values[:2] == (1, 5) else record
        for record in whole.records
    )
    bloody = replace(whole, records=dead)
    assert "died in room 1/5" in str(palisade.why_left_out(bloody))
    assert palisade.judge([*four()[:3], bloody]).outcome == "undecided"


def test_a_match_at_another_speed_does_not_count():
    wrong = replace(match(8), notes=("The match ran at speed 4.1 after the start.",))
    assert "speed" in str(palisade.why_left_out(wrong))
    assert palisade.judge([*four()[:3], wrong]).outcome == "undecided"


def test_a_match_with_other_rooms_does_not_count():
    trial = played(("room", (0, 0, 0, 3, 0, 1, 0, -1, -1, 0, 0, 10)), ("done", (5000,)))
    assert "not those of the plan" in str(palisade.why_left_out(trial))
    assert "check: attack-move past an enemy" in palisade.describe(trial)


@pytest.mark.parametrize(("gap", "says"), [(4, "they go around"), (0, "they do not"), (2, "open")])
def test_the_gap_has_its_own_mark(gap: int, says: str):
    assert palisade.judge_gap(four(gap=gap)).startswith(says)


def test_later_than_two_minutes_is_not_inside():
    room = palisade.Room(0, 0, 0, 0, 0, 1, 0, 120_001, -1, 0, 0, 10)
    assert not room.inside


def test_a_match_that_ended_early_is_no_evidence():
    with pytest.raises(EvidenceError, match="end"):
        _ = palisade.why_left_out(played())
