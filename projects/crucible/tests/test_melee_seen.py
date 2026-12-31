"""A test match proves only what its report shows, and it has to be able to say no."""

import json
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest
from seen_reports import CATALOGUE, MATCH, POOL, good

from crucible.bench.judge import NOT_MEASURABLE, PROVEN, WRONG
from crucible.bench.result import Values
from crucible.melee.seen.judge import Report, judge, uncaught
from crucible.melee.seen.plan import (
    ALL_GONE,
    BEFORE,
    END,
    FIRST_GONE,
    KINGS_GONE,
    LATER,
    MINUTE,
    PLAY,
    TOWN_RAZED,
    Given,
    Plan,
    as_stored,
    from_stored,
)

GOTHS = 4  # the player of the Goths in the first match
FIRST_MATCH = Path(__file__).parents[1] / "proofs" / "melee-795188746.json"


def _judged(values: Values) -> Report:
    return judge(CATALOGUE, POOL, MATCH, values)


def _of(report: Report, player: int, modifier: str) -> str:
    return next(v.what for g, v in report.numbers.items() if (g.player, g.id) == (player, modifier) and not g.withheld)


def _set(values: Values, player: int, what: str, value: float, stages: range) -> Values:
    return values | {(MATCH.play_line(player, what), stage): value for stage in stages}


def test_a_whole_report_passes_all_but_the_traps() -> None:
    report = _judged(good())
    assert {report.play[p].what for p in range(2, 9)} == {PROVEN}
    assert {v.what for g, v in report.numbers.items() if not g.withheld} == {PROVEN}
    assert {v.what for v in report.goals.values()} == {PROVEN}
    assert uncaught(report) == []


@pytest.mark.parametrize(
    ("what", "value", "said"),
    [
        ("age", 1, "Castle Age"),
        ("villagers", 29, "civilians"),
        ("soldiers", 9, "soldiers"),
        ("kills", 0, "killed"),
    ],
)
def test_a_computer_player_that_does_too_little_is_refused(what: str, value: float, said: str) -> None:
    report = _judged(_set(good(), GOTHS, what, value, range(MINUTE + 1, MINUTE + END + 1)))
    assert report.play[GOTHS].what == WRONG
    assert said in report.play[GOTHS].why


def test_being_out_early_is_refused() -> None:
    report = _judged(_set(good(), GOTHS, "out", 1, range(MINUTE + 10, MINUTE + END + 1)))
    assert "out" in report.play[GOTHS].why


def test_a_match_that_was_left_early_judges_no_play_and_no_goal() -> None:
    values = {key: each for key, each in good().items() if key[1] < MINUTE + 20}
    report = _judged(values)
    assert {v.what for v in report.play.values()} == {NOT_MEASURABLE}
    assert {v.what for v in report.goals.values()} == {NOT_MEASURABLE}
    assert _of(report, GOTHS, "war_drums") == PROVEN
    assert uncaught(report)  # You were not seen to fail, so nothing of this match counts.


def test_a_number_that_did_not_change_is_wrong() -> None:
    values = good()
    same = {
        (number, stage): values[number, BEFORE]
        for number, line in enumerate(MATCH.lines)
        for stage in (1, 2)
        if line.player == GOTHS
    }
    report = _judged(values | same)
    assert _of(report, GOTHS, "war_drums") == WRONG
    assert _of(report, GOTHS + 1, "war_drums") == PROVEN


def test_a_number_that_was_not_read_proves_nothing() -> None:
    values = {key: each for key, each in good().items() if key[1] not in (1, 2)}
    assert {v.what for v in _judged(values).numbers.values()} == {NOT_MEASURABLE}


def test_a_trap_that_passes_is_named() -> None:
    values = good()
    for number, line in enumerate(MATCH.lines):
        trap = next(g for g in MATCH.given if g.withheld)
        if line.player == trap.player and line.key.attribute == 101:  # train time
            war_drums = values[number, BEFORE] / 1.5
            values |= {(number, 1): float(int(war_drums + 0.5)), (number, 2): float(int(war_drums + 0.5))}
    assert any("war_drums" in each for each in uncaught(_judged(values)))


@pytest.mark.parametrize(
    ("goal", "player", "out", "stage"),
    [("king", 2, 0, KINGS_GONE), ("king", 8, 1, KINGS_GONE), ("raze", 5, 0, ALL_GONE), ("raze", 8, 1, ALL_GONE)],
)
def test_a_goal_that_puts_out_the_wrong_players_is_wrong(goal: str, player: int, out: float, stage: int) -> None:
    report = _judged(_set(good(), player, "out", out, range(stage, stage + 1)))
    assert report.goals[goal].what == WRONG


def test_out_when_only_the_first_of_two_town_centers_fell_is_wrong() -> None:
    values = _set(good(), 5, "out", 1, range(FIRST_GONE, ALL_GONE + 1))
    report = _judged(_set(values, 5, "tc109", 0, range(FIRST_GONE, ALL_GONE + 1)))
    assert report.goals["raze"].what == WRONG
    assert "first" in report.goals["raze"].why
    assert report.goals["king"].what == PROVEN


def test_raze_is_not_shown_where_no_second_town_center_came() -> None:
    values = good()
    for player in (5, 6):
        values = _set(values, player, "tc109", 1, range(KINGS_GONE, KINGS_GONE + 1))
    assert _judged(values).goals["raze"].what == NOT_MEASURABLE


def test_others_are_spared_ones_when_the_last_two_fell_early() -> None:
    values = good()
    for player in (7, 8):
        values = _set(values, player, "out", 1, range(MINUTE + 20, ALL_GONE + 1))
    assert {v.what for v in _judged(values).goals.values()} == {PROVEN}


def test_a_report_of_another_difficulty_is_refused() -> None:
    values = good() | {(MATCH.difficulty_line(), BEFORE): 2}
    assert any("Hard" in each for each in uncaught(_judged(values)))


def test_a_plan_is_read_back_as_it_was_written() -> None:
    assert from_stored(as_stored(MATCH)) == MATCH


def test_every_computer_player_gets_every_curse_at_its_last_level() -> None:
    drums = [g for g in MATCH.given if g.id == "war_drums" and not g.withheld]
    assert [(g.player, g.level) for g in drums] == [(player, 3) for player in range(2, 9)]
    assert sum(g.full for g in drums) == 1
    assert not any(isinstance(g, Given) and g.id.startswith("no_") for g in MATCH.given)


def test_nothing_is_expected_of_a_class_that_a_unit_lacks() -> None:
    number, line = next((n, each) for n, each in enumerate(MATCH.lines) if each.key.damage_class)
    lacks = {f"{line.key.attribute}:{line.key.damage_class}": [line.key.number]}
    values = good()
    values |= {(number, stage): values[number, BEFORE] for stage in (1, 2)}  # the game adds nothing to it
    report = judge(replace(CATALOGUE, lacks=lacks), POOL, MATCH, values)
    of_player = {g.id: v.what for g, v in report.numbers.items() if g.player == line.player}
    assert WRONG not in of_player.values()


def _played() -> tuple[Plan, Values]:
    """Give the plan and the values of the first match that the game played."""
    kept = cast("dict[str, object]", json.loads(FIRST_MATCH.read_text(encoding="utf-8")))
    rows = cast("list[tuple[int, int, float]]", kept["values"])
    return from_stored(kept["plan"]), {(line, stage): value for line, stage, value in rows}


def _end(change: tuple[int, str, float, int] | None = None) -> dict[str, str]:
    found, values = _played()
    if change:
        player, what, value, stage = change
        values[found.play_line(player, what), stage] = value
    return {name: verdict.what for name, verdict in judge(CATALOGUE, POOL, found, values).goals.items()}


# The game was seen to count one building more for a moment: 15 seconds after the Kings fell each of the two had 1,
# and 20 seconds later none. After the last Town Centers fell there is no later reading.
def test_the_first_match_shows_the_king_and_not_yet_raze() -> None:
    assert _end() == {"king": PROVEN, "raze": NOT_MEASURABLE}


@pytest.mark.parametrize(
    ("goal", "change"),
    [
        ("king", (2, "soldiers", 1, KINGS_GONE)),
        ("king", (3, "tc109", 1, KINGS_GONE)),
        ("king", (2, "buildings", 1, FIRST_GONE)),
        ("king", (3, "villagers", 1, ALL_GONE)),
        ("king", (2, "out", 0, ALL_GONE)),
        ("raze", (5, "soldiers", 1, ALL_GONE)),
        ("raze", (6, "tc109", 1, ALL_GONE)),
    ],
)
def test_what_an_enemy_keeps_or_comes_back_with_is_wrong(goal: str, change: tuple[int, str, float, int]) -> None:
    assert _end(change)[goal] == WRONG


def test_a_reading_after_the_end_shows_raze() -> None:
    found, values = _played()
    for what in PLAY:
        for player in range(1, len(found.civs) + 1):
            line = found.play_line(player, what)
            gone = what == "buildings" and player in TOWN_RAZED
            values[line, LATER] = 0.0 if gone else values[line, ALL_GONE]

    assert judge(CATALOGUE, POOL, found, values).goals["raze"].what == PROVEN
