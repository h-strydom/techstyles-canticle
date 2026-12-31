"""The numbers of each player: what the script of a battle keeps, and what is read from its file."""

import math

from report_files import written
from xs_report import Match

from crucible import report
from crucible.report_numbers import MINUTES, NAMES, unique_units

PLAYERS = ((1, 1, 0, -1), (2, 1, 0, -1))


def told(match: Match) -> report.Report:
    """Read the file of this match: a start as the game would write it, and behind it what its script writes."""
    start = written(1, 100, 0, PLAYERS, version=6)
    return report.read(start[:4] + report.VERSION.to_bytes(4, "little") + start[8:] + match.tail(), 1)


def test_each_count_of_the_game_stands_under_its_own_name() -> None:
    match = Match((1, 2))
    match.holds(100)
    match.counts |= {(2, "cAttributeKills"): 7, (2, "cVillagerClass"): 3, (2, "cAttributePlayer1Razings"): 2}
    match.second(5)
    you, enemy = told(match).players
    assert (enemy.numbers["kills"], enemy.numbers["villagers"], enemy.numbers["razed_of_player_1"]) == (7, 3, 2)
    assert you.numbers["kills"] == 0


def test_the_zeros_of_the_end_take_nothing_away() -> None:
    """The game counts 0 in its last tick, and a player who is gone has nothing."""
    match = Match((1, 2))
    counts = {(1, "cAttributeKills"): 9, (1, "cAttributeFood"): 250, (1, "cAttributePopulation"): 40}
    match.holds(100)
    match.counts |= counts
    match.second(70)
    match.counts |= dict.fromkeys(counts, 0)
    match.holds(0)
    match.second(71)
    match.leave(1)
    match.second(72)
    numbers = told(match).players[0].numbers
    kept = [numbers[name] for name in ("kills", "food_left", "population", "most_population")]
    assert kept == [9, 250, 40, 40]


def test_the_highest_population_stays_though_it_falls_again() -> None:
    match = Match((1, 2))
    match.holds(100)
    for second, population in ((10, 12), (20, 80), (30, 33)):
        match.counts[1, "cAttributePopulation"] = population
        match.second(second)
    numbers = told(match).players[0].numbers
    assert (numbers["most_population"], numbers["population"]) == (80, 33)


def test_an_age_is_the_second_at_which_it_was_first_seen() -> None:
    match = Match((1, 2))
    match.holds(100)
    for second, age in ((10, 0), (600, 1), (700, 1), (900, 2)):
        match.counts[1, "cAttributeCurrentAge"] = age
        match.second(second)
    numbers = told(match).players[0].numbers
    assert (numbers["second_of_feudal_age"], numbers["second_of_castle_age"]) == (600, 900)
    assert "second_of_imperial_age" not in numbers  # never reached, which is not 0


def test_the_course_holds_one_point_for_each_minute_and_ends_at_its_bound() -> None:
    match = Match((1, 2))
    match.holds(100)
    for second, population in ((1, 4), (30, 9), (61, 15), (179, 21)):
        match.counts[1, "cAttributePopulation"] = population
        match.second(second)
    assert told(match).players[0].course["population"] == (4, 15, 21)
    match.second(60 * MINUTES + 5)
    assert len(told(match).players[0].course["population"]) == 3


def test_what_is_no_count_of_a_match_is_not_kept() -> None:
    bad = {"kills": math.inf, "razings": math.nan, "relics": 1e12, "conversions": 4.0}
    numbers = report.read(written(1, 100, 0, PLAYERS, numbers=[bad]), 1).players[0].numbers
    assert numbers["conversions"] == 4
    assert not {"kills", "razings", "relics"} & numbers.keys()


def test_a_report_with_fewer_names_reads_by_the_start_of_the_list() -> None:
    content = written(1, 100, 0, PLAYERS, numbers=[{NAMES[0]: 5.0}])
    assert report.read(content, 1).players[0].numbers[NAMES[0]] == 5
    assert report.read(content[:-4], 1).outcome is report.Outcome.NOT_SEEN


def test_a_report_of_the_version_before_still_counts() -> None:
    found = report.read(written(1, 100, 1, ((1, 1, 0, -1), (2, 0, 1, 90)), version=6), 1)
    assert (found.outcome, found.defeated, found.players) == (report.Outcome.WON, (True,), ())


def test_unique_units_count_together_and_the_most_at_once_stays() -> None:
    match = Match((1, 2))
    match.holds(100)
    first, second = unique_units()[:2]
    for at, many in ((10, 6), (20, 1)):
        match.counts |= {(1, first): many, (1, second): 2}
        match.second(at)
    numbers = told(match).players[0].numbers
    assert (numbers["unique_units"], numbers["most_unique_units"]) == (3, 8)


def test_a_player_who_had_a_king_and_has_none_has_lost_it_at_that_second() -> None:
    match = Match((1, 2))
    match.holds(100)
    match.counts[2, 434] = 1
    match.second(30)
    del match.counts[2, 434]
    match.second(40)
    match.second(50)
    you, enemy = told(match).players
    assert enemy.numbers["second_of_losing_every_king"] == 40
    assert "second_of_losing_every_king" not in you.numbers  # never had one
