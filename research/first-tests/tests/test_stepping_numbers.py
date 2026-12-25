import math
from dataclasses import replace

import pytest
from invented_match import played

from first_tests import stepping
from first_tests.evidence import EvidenceError, Played
from matches.state import Value

UNITS: list[tuple[str, tuple[Value, ...]]] = [
    ("unit", (player, kind, 0.96, reach, 2.0, 0.35, 30.0)) for player in (1, 2) for kind, reach in ((4, 4.0), (75, 0.0))
]


def fight(way: int, left: int, hit: int, amount: float = 24, at_end: int = 0) -> tuple[Value, ...]:
    """The archers shoot every 2 seconds, from second 3 to the hit. `left` of 7 men live at the end, and 4 archers."""
    notes = [number for when in range(3000, hit, 2000) for number in (float(when), amount, 7.0)]
    count = len(notes) // 3
    return (0, 0, way, 0, 1, 1, 7, left, 4, 40_000, 3000, hit, at_end, count, count, tuple(notes))


def match(gain: int, *, speed: int = 2, kept: float = 1, hit: int = 13_500, at_end: int = 0) -> Played:
    """40 fights for each way. Stepping back kills 2 + gain men, and standing 2."""
    records = list(UNITS)
    for number in range(40):
        records.append(("fight", fight(0, 5, 8500)))
        records.append(("fight", fight(1, 5 - gain, hit, 24 * kept, int(number < at_end))))
    return played(*records, ("done", (0, 7, 500, 1850)), speed=speed)


def eight(*gains: int, kept: float = 1, hit: int = 13_500) -> list[Played]:
    return [match(gain, kept=kept, hit=hit) for gain in gains]


def test_a_clear_gain_passes():
    verdict = stepping.judge(eight(3, 3, 3, 3, 2, 3, 3, 3))
    assert (verdict.outcome, verdict.why[:9]) == ("pass", "gain 2.88")


def test_no_gain_fails_when_it_stepped_back_well():
    verdict = stepping.judge(eight(0, 0, 1, 0, 0, 0, 1, 0))
    assert verdict.outcome == "fail"
    assert "100% of the shots kept, and hit 5.0 s later" in verdict.why


@pytest.mark.parametrize(("kept", "hit"), [(0.89, 13_500), (1, 12_400)])
def test_no_gain_of_a_clumsy_script_decides_nothing(kept: float, hit: int):
    verdict = stepping.judge(eight(0, 0, 1, 0, 0, 0, 1, 0, kept=kept, hit=hit))
    assert (verdict.outcome, verdict.why[:21]) == ("undecided", "it did not step back ")


def test_a_wide_range_decides_nothing():
    assert stepping.judge(eight(5, 0, 5, 0, 5, 0, 0, 0)).outcome == "undecided"


def test_the_range_is_that_of_the_t_distribution():
    """Average 0.25 and deviation 0.4629, so half of the range is 2.3646 * 0.4629 / sqrt(8) = 0.387."""
    assert "gain 0.25, from -0.14 to 0.64" in stepping.judge(eight(0, 0, 1, 0, 0, 0, 1, 0)).why


def test_a_missing_match_decides_nothing():
    assert stepping.judge(eight(3, 3, 3, 3, 3, 3, 3)).outcome == "undecided"
    assert stepping.judge([*eight(3, 3, 3, 3, 3, 3, 3), match(3, speed=8)]).outcome == "undecided"


def test_a_match_at_another_speed_does_not_count():
    wrong = replace(match(3), notes=("The match ran at speed 4.1 after the start.",))
    assert "speed" in str(stepping.why_left_out(wrong))
    assert stepping.judge([*eight(3, 3, 3, 3, 3, 3, 3), wrong]).outcome == "undecided"


def test_too_many_squads_at_the_end_of_a_lane_leave_the_match_out():
    assert stepping.why_left_out(match(3, at_end=4)) is None
    assert "5 squads" in str(stepping.why_left_out(match(3, at_end=5)))
    assert stepping.judge([*eight(3, 3, 3, 3, 3, 3, 3), match(3, at_end=5)]).outcome == "undecided"


def _one(first_hit: int, *damage: tuple[float, float, float]) -> stepping.Fight:
    return stepping.Fight(0, 0, 0, 0, 1, 1, 7, 0, 8, 20_000, 3000, first_hit, 0, 0, len(damage), damage)


def test_the_first_volley_and_a_part_of_a_reload_are_left_out():
    """The time begins at 4 s. Until 9.9 s two whole reloads fit, and the volley at 9 s is in none of them."""
    shots = [(3000.0 + 2000 * number, 24.0, 7.0) for number in range(4)]
    assert _one(9900, *shots).reloads() == [24, 24]
    assert _one(5900, *shots[:2]).reloads() == []


def test_a_reload_without_a_shot_counts_as_nothing():
    assert _one(8000, (3000, 24, 7), (7000, 24, 7)).reloads() == [0, 24]


def test_a_reload_in_which_a_man_dies_is_left_out():
    assert _one(10_000, (3000, 24, 7), (5000, 20, 6), (7000, 24, 6), (9000, 24, 6)).reloads() == [24, 24]


def test_archers_that_nobody_hits_shoot_without_end():
    never = _one(-1, (3000, 24, 7))
    assert never.free_time == math.inf
    assert len(never.reloads()) == 8
    assert never.won


def test_other_units_than_in_the_plan_stop_the_reading():
    whole = match(0)
    slower = tuple(
        replace(record, values=(*record.values[:2], 0.9, *record.values[3:])) if record.name == "unit" else record
        for record in whole.records
    )
    with pytest.raises(EvidenceError, match="Calculate again"):
        _ = stepping.judge([replace(whole, records=slower)])


def test_a_missing_fight_or_note_is_no_evidence():
    whole = match(0)
    with pytest.raises(EvidenceError, match="79 fights"):
        _ = stepping.why_left_out(replace(whole, records=(*whole.records[:-2], whole.records[-1])))
    full = [("fight", (*fight(0, 5, 8500)[:-2], 61, (1.0, 1.0, 7.0)))] * 80
    with pytest.raises(EvidenceError, match="no room"):
        _ = stepping.why_left_out(played(*UNITS, *full, ("done", (0,))))


def trial(*settings: tuple[int, float, int]) -> Played:
    """80 fights of the trials: for each setting how many men are left, the shots kept, and the first hit."""
    records = list(UNITS)
    for number in range(80):
        setting = number % len(settings)
        left, kept, hit = settings[setting]
        way, first, second, _setting, *others = fight(1, left, hit, 24 * kept)
        records.append(("fight", (way, first, second, setting, *others)))
    return played(*records, ("done", (2, 7, 400, 1850)))


def test_the_best_setting_is_one_that_steps_back_well():
    standing = played(*UNITS, *[("fight", fight(0, 5, 8500))] * 80, ("done", (1, 0, 0, 0)))
    clumsy_but_best, good, better = (0, 0.8, 13_500), (3, 1, 13_500), (2, 1, 13_500)
    settings = stepping.settings([standing, trial(clumsy_but_best, good, better)])
    assert [each["steps back well"] for each in settings] == [False, True, True]
    assert [each["gain"] for each in settings] == [5, 2, 3]
    assert [each["best"] for each in settings] == [False, False, True]


def test_without_a_setting_that_steps_back_well_there_is_no_best_one():
    standing = played(*UNITS, *[("fight", fight(0, 5, 8500))] * 80, ("done", (1, 0, 0, 0)))
    settings = stepping.settings([standing, trial((0, 0.8, 13_500), (0, 1, 12_400))])
    assert not any(each["best"] or each["steps back well"] for each in settings)


def test_the_groups_of_a_trial():
    numbers = stepping.describe(match(1))
    assert list(numbers)[2:] == ["7 men, standing, setting 0", "7 men, stepping back, setting 0"]


def test_a_small_gain_fails_without_the_mark_for_good_steps():
    clumsy = eight(0, 0, 1, 0, 0, 0, 1, 0, kept=0.8)
    assert stepping.judge(clumsy).outcome == "undecided"
    assert stepping.judge(clumsy, needs_good_steps=False).outcome == "fail"


EARLIER = (4, 5, 4, 5, 4, 5, 4, 5)


@pytest.mark.parametrize(
    ("now", "outcome"),
    [
        ((4, 5, 4, 5, 4, 5, 4, 5), "the same"),
        ((3, 3, 3, 3, 3, 3, 3, 3), "smaller"),
        ((1, 0, 0, 0, 1, 0, 0, 0), "gone"),
        ((6, 6, 7, 6, 6, 7, 6, 6), "larger"),
        ((4, 4, 4, 4, 3, 4, 4, 4), "unclear"),
    ],
)
def test_what_is_left_of_the_earlier_gain(now: tuple[int, ...], outcome: str):
    assert stepping.compare(eight(*EARLIER), eight(*now)).outcome == outcome


def test_the_range_of_a_comparison_is_that_of_welch():
    """Worked out by hand: the variances are 2/7 and 0, so 7 degrees of freedom, and 2.365 * sqrt(2/7/8) = 0.447."""
    assert stepping.compare(eight(*EARLIER), eight(*[3] * 8)).why == "earlier minus now 1.50, from 1.05 to 1.95"


def test_nothing_is_compared_when_a_match_is_missing():
    with pytest.raises(EvidenceError, match="7 of 8"):
        _ = stepping.compare(eight(*EARLIER), eight(*[3] * 7))
