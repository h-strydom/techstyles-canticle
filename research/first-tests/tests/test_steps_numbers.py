from dataclasses import replace
from typing import cast

import pytest
from invented_match import played

from first_tests import steps
from first_tests.evidence import EvidenceError, Played
from matches.state import Value

UNITS: list[tuple[str, tuple[Value, ...]]] = [
    ("unit", (player, kind, 0.96, reach, 2.0, 0.35, 30.0)) for player in (1, 2) for kind, reach in ((4, 4.0), (75, 0.0))
]
A, B, C = steps.KEEP, steps.CHOOSE, steps.STEP


def fight(place: int, kind: tuple[int, int], turn: int, killed: int, shots: float = 1) -> tuple[Value, ...]:
    """All 8 archers live at the end. They shoot every 2 seconds, from second 3 to the first hit at 8.5."""
    men, way = kind
    notes = [number for when in (3000, 5000, 7000) for number in (float(when), 24 * shots, float(men))]
    counts = (men, men - killed, 8, 40_000, 3000, 8500, 0, 14 if way == C else 0, 3)
    return (place % 5, place // 5, way, 0, 1 + turn % 2, 1 - turn // 2 % 2 * 2, *counts, tuple(notes))


def match(five: int, eight: int, *, speed: int = 2, shots: float = 1, at_end: int = 0) -> Played:
    """16 fights of each kind. The standing archers kill 1 man, and the steps add `five` and `eight` to that."""
    killed = {(5, A): 1, (5, B): 1, (5, C): 1 + five, (8, B): 1, (8, C): 1 + eight}
    fights: list[tuple[str, tuple[Value, ...]]] = []
    for (men, way), number in killed.items():
        for turn in range(16):
            place = len(fights)
            made = fight(place, (men, way), turn, number, shots if way == B else 1)
            made = (*made[:12], int(place < at_end), *made[13:])
            fights.append(("fight", made))
    whole = played(*UNITS, *fights, ("done", (0, 600, 1850, 1850)), speed=speed)
    return replace(whole, computer_orders=0)


def eight(five: tuple[int, ...], more: tuple[int, ...], shots: float = 1) -> list[Played]:
    return [match(one, other, shots=shots) for one, other in zip(five, more, strict=True)]


CLEAR = (2, 2, 1, 2, 2, 1, 2, 2)
NOTHING = (0, 0, 1, 0, 0, 0, 1, 0)


def test_a_gain_against_both_passes():
    verdict = steps.judge(eight(CLEAR, CLEAR))
    assert verdict.outcome == "pass"
    assert verdict.why.startswith("against 5 1.75, from 1.36 to 2.14; against 8 1.75")


def test_no_gain_against_five_fails_whatever_happens_against_eight():
    assert steps.judge(eight(NOTHING, NOTHING)).outcome == "fail"
    assert steps.judge(eight(NOTHING, CLEAR)).outcome == "fail"


def test_a_gain_only_against_five_is_undecided():
    verdict = steps.judge(eight(CLEAR, NOTHING))
    assert (verdict.outcome, verdict.why[:14]) == ("undecided", "only against 5")


def test_a_gain_that_moves_much_is_undecided():
    """The average reaches 1, but the range holds 0."""
    verdict = steps.judge(eight((4, 0, 4, 0, 4, 0, 0, 0), CLEAR))
    assert verdict.outcome == "undecided"
    assert "against 5 1.50, from -0.2" in verdict.why


@pytest.mark.parametrize(("shots", "outcome"), [(0.94, "undecided"), (0.96, "pass")])
def test_when_the_choice_costs_shots_nothing_is_decided(shots: float, outcome: str):
    assert steps.judge(eight(CLEAR, CLEAR, shots)).outcome == outcome
    assert steps.judge(eight(NOTHING, CLEAR, shots)).outcome == ("fail" if outcome == "pass" else outcome)


@pytest.mark.parametrize("orders", [None, 1])
def test_a_match_with_orders_of_the_computer_players_or_without_a_count_decides_nothing(orders: int | None):
    first, *others = eight(CLEAR, CLEAR)
    verdict = steps.judge([replace(first, computer_orders=orders), *others])
    assert (verdict.outcome, "computer players" in verdict.why) == ("undecided", True)


def test_eight_matches_at_speed_2_have_to_count():
    seven = eight(CLEAR, CLEAR)[1:]
    assert steps.judge(seven).outcome == "undecided"
    assert steps.judge([*seven, match(2, 2, speed=8)]).outcome == "undecided"
    assert "5 squads" in str(steps.why_left_out(match(2, 2, at_end=5)))
    assert steps.judge([*seven, match(2, 2, at_end=5)]).outcome == "undecided"


def changed(whole: Played, changes: dict[int, Value], *, way: int, fights: int) -> Played:
    """Put other values into the first fights of a way against 5."""
    records = list(whole.records)
    found = [at for at, each in enumerate(records) if each.name == "fight" and each.values[2] == way]
    for at in found[:fights]:
        values = tuple(changes.get(place, value) for place, value in enumerate(records[at].values))
        records[at] = replace(records[at], values=values)
    return replace(whole, records=tuple(records))


@pytest.mark.parametrize(
    ("changes", "way", "fights"),
    [
        ({2: C, 13: 14}, A, 1),  # another way
        ({4: 2}, A, 1),  # the other side
        ({5: -1}, A, 1),  # the other direction
        ({5: 1}, C, 16),  # all in one direction
    ],
)
def test_other_kinds_of_fight_than_in_the_plan_are_no_evidence(changes: dict[int, Value], way: int, fights: int):
    with pytest.raises(EvidenceError, match="kinds of fight"):
        _ = steps.describe(changed(match(2, 2), changes, way=way, fights=fights))


def test_a_lane_has_one_fight_in_each_round():
    with pytest.raises(EvidenceError, match="lane"):
        _ = steps.describe(changed(match(2, 2), {0: 0, 1: 0}, way=A, fights=2))


@pytest.mark.parametrize("way", [A, B])
def test_archers_that_shall_stand_do_not_step(way: int):
    with pytest.raises(EvidenceError, match="stepped"):
        _ = steps.describe(changed(match(2, 2), {13: 1}, way=way, fights=1))


def test_archers_that_shall_step_back_do_so():
    whole = match(2, 2)
    assert steps.describe(changed(whole, {13: 2}, way=C, fights=1))
    with pytest.raises(EvidenceError, match="hardly"):
        _ = steps.describe(changed(whole, {13: 2}, way=C, fights=2))
    found = cast("dict[str, object]", steps.describe(whole)["5 men, C, stepping back"])
    assert (found["steps in a fight"], found["fewest steps"]) == (14.0, 14)


def test_the_verdict_says_what_the_choice_of_target_gives():
    assert "B minus A 0.00, from 0.00 to 0.00" in steps.judge(eight(CLEAR, CLEAR)).why


def trial(shots: float) -> Played:
    fights = [
        ("fight", fight(place, (5, place % 2), place // 2, 1, shots if place % 2 == B else 1)) for place in range(80)
    ]
    return replace(played(*UNITS, *fights, ("done", (1, 600, 1850, 1850))), computer_orders=0)


def test_a_trial_says_how_many_shots_the_choice_keeps_and_never_counts():
    assert steps.describe(trial(0.9))["shots of B, as a part of A"] == 0.9
    assert steps.judge([*eight(CLEAR, CLEAR)[1:], trial(1)]).outcome == "undecided"


def test_units_outside_of_their_lane_are_counted_for_their_kind_of_fight():
    """The first 16 fights are those of A, and the next 16 those of B. Lane 1 in round 3 is the 17th."""
    whole = match(2, 2)
    left = played(
        ("left", (0, 0, 75, 9, 4000, 1200, 2.5)),
        ("left", (0, 0, 75, 10, 4200, 400, 0.5)),
        ("left", (1, 3, 4, 2, 9000, 200, 0.1)),
    )
    numbers = steps.describe(replace(whole, records=(*whole.records, *left.records[1:])))
    names = ("fights with a unit outside of its lane", "archers outside", "men outside", "longest outside, ms")
    found = {way: cast("dict[str, object]", numbers[f"5 men, {steps.WAYS[way]}"]) for way in (A, B, C)}
    counts = [[found[way][name] for name in names] for way in (A, B, C)]
    assert counts == [[1, 0, 2, 1200], [1, 1, 0, 200], [0, 0, 0, 0]]
    assert found[A]["furthest outside, tiles"] == 2.5


def test_a_note_of_another_form_is_refused():
    whole = match(2, 2)
    with pytest.raises(EvidenceError, match="another form"):
        _ = steps.describe(replace(whole, records=(*whole.records, *played(("left", (0, 0, 75))).records[1:])))


def test_what_has_no_mark_comes_with_its_range():
    numbers = steps.also(eight(CLEAR, NOTHING), 2)
    assert numbers["choosing again, B minus A against 5"] == "0.00, from 0.00 to 0.00"
    assert cast("dict[str, str]", numbers["5 men, C, stepping back"])["men killed"] == "2.75, from 2.36 to 3.14"
    assert steps.also(eight(CLEAR, NOTHING), 8) == {}


def test_stopped_fights_lane_ends_and_units_outside_come_with_their_range():
    """In half of the matches 2 of the 16 fights of A were stopped, and one ended at the end of its lane."""
    odd = changed(match(2, 2, at_end=1), {9: 60_000}, way=A, fights=2)
    left = played(("left", (0, 0, 75, 9, 4000, 1200, 2.5))).records[1:]
    odd = replace(odd, records=(*odd.records, *left))
    numbers = steps.also([odd, match(2, 2)] * 4, 2)
    found = cast("dict[str, str]", numbers["5 men, A, standing"])
    assert found["stopped with both alive, of 1"] == "0.06, from 0.01 to 0.12"
    assert found["at the end of the lane, of 1"] == found["with a unit outside of its lane, of 1"]
    assert found["with a unit outside of its lane, of 1"] == "0.03, from 0.00 to 0.06"
