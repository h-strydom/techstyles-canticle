from dataclasses import replace

import pytest
from invented_match import played

from first_tests import orders
from first_tests.evidence import EvidenceError, Played


def match(late: list[int], speed: int = 2, thought: int = 51, stood: int = 1, notes: tuple[str, ...] = ()) -> Played:
    """150 orders: the first ones as late as the list says, -1 for one that never moved, and the others 200 ms."""
    records: list[tuple[str, tuple[int, ...]]] = [("orders", (7, 9000, 0, 0, 400))]
    for number in range(1, 151):
        asked = 60_000 + 4000 * number
        delay = late[number - 1] if number <= len(late) else 200
        moved = asked + delay if delay >= 0 else -1
        records.append(("outside", (number, stood, asked, asked + 130, moved, thought)))
        records.append(("own", (number, 1, asked + 2000, asked + 2066)))
    return played(*records, speed=speed, notes=notes)


def test_all_in_time_passes():
    verdict = orders.judge([match([]), match([])])
    assert (verdict.outcome, verdict.why[:10]) == ("pass", "300 of 300")


@pytest.mark.parametrize(("too_late", "outcome"), [(15, "pass"), (16, "fail")])
def test_the_mark_lies_at_285(too_late: int, outcome: str):
    assert orders.judge([match([501] * too_late), match([])]).outcome == outcome


def test_exactly_half_a_second_is_in_time_and_never_is_late():
    assert orders.describe(match([500, 501, -1]))["in time"] == 148
    assert orders.describe(match([500, 501, -1]))["without movement"] == 1


def test_an_order_that_never_arrived_is_late():
    lost = match([])
    records = tuple(
        record if record.name != "outside" else type(record)(0, 0, "outside", (*record.values[:2], -1, -1, -1, -1))
        for record in lost.records
    )
    never = Played(lost.name, 2, (), records, {7: 150})
    assert orders.judge([never, never]).outcome == "fail"
    assert orders.describe(never)["in time"] == 0


def test_a_movement_long_after_the_order_is_another_one():
    order = orders.Order(asked=0, got=100, moved=2101, thought=50)
    assert order.late is None


def test_a_missing_match_decides_nothing():
    assert orders.judge([match([])]).outcome == "undecided"
    assert orders.judge([match([]), match([], stood=0)]).outcome == "undecided"
    assert "outside 1" in str(orders.why_left_out(match([], stood=0)))
    frozen = match([], notes=("The computer of the game stood still for about 9 s.",))
    assert "stood still" in str(orders.why_left_out(frozen))


def test_a_match_at_another_speed_does_not_count():
    wrong = match([], notes=("The match ran at speed 4.1 after the start.",))
    assert "speed" in str(orders.why_left_out(wrong))
    assert orders.judge([match([]), wrong]).outcome == "undecided"


def _nothing_arrived(answered: dict[int, int] | None = None) -> Played:
    """A match with the mark 7 in which no order came back to the script."""
    whole = match([])
    records = tuple(
        replace(record, values=(*record.values[:3], -1, -1, -1)) if record.name == "outside" else record
        for record in whole.records
    )
    return replace(whole, records=records, answered=answered or {})


def test_a_match_without_the_program_outside_does_not_count():
    assert "did not run" in str(orders.why_left_out(_nothing_arrived()))
    assert "did not run" in str(orders.why_left_out(_nothing_arrived({8: 150})))
    assert orders.judge([match([]), _nothing_arrived()]).outcome == "undecided"


def test_answers_that_all_got_lost_are_a_fail():
    lost = _nothing_arrived({7: 150})
    assert orders.why_left_out(lost) is None
    assert orders.judge([match([]), lost]).outcome == "fail"


def test_an_answer_without_thinking_is_no_evidence():
    with pytest.raises(EvidenceError, match="50 ms"):
        _ = orders.judge([match([], thought=49), match([])])


def test_the_time_left_is_on_the_clock():
    numbers = orders.describe(match([400] * 150, speed=8))
    assert numbers["time left on the clock"] == {"middle": 12.5, "shortest 5%": 12.5}


def test_the_speed_for_tests_needs_all_lower_speeds():
    good = {speed: [match([], speed=speed)] * 2 for speed in (2, 4, 8)}
    bad_four = [match([900] * 150, speed=4)] * 2
    assert orders.speed_for_tests([*good[2], *good[4], *good[8]]) == 8
    assert orders.speed_for_tests([*good[2], *bad_four, *good[8]]) == 2
    assert orders.speed_for_tests([*good[4], *good[8]]) is None


def test_a_match_that_ended_early_is_no_evidence():
    with pytest.raises(EvidenceError, match="0 orders"):
        _ = orders.describe(played())
