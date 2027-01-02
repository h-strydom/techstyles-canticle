"""Who killed a King, and what that brings him. All counts are made up."""

from dataclasses import replace
from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.trigger_lists import PanelLocation  # pyright: ignore[reportMissingTypeStubs] it has none
from report_files import written
from xs_report import Match

from crucible import report
from crucible.battle import Battle, Player
from crucible.king import KingBonus
from crucible.scenario_file import write
from scenarios.library import Trigger, opened

KING = 434
ROOM = 32  # the player attribute that adds to the population limit
FOOD, WOOD, STONE, GOLD = range(4)
BONUS = KingBonus(stock=True, trickle=10, room=10, line=True, draws=1)
DISPLAY_INSTRUCTIONS, SEND_CHAT = 20, 3
FOUR = (Player("Britons", 1), Player("Franks", 2), Player("Goths", 3), Player("Mongols", 4))


def hunt(bonus: KingBonus | None = None, population: tuple[int, int] = (200, 200)) -> Match:
    """Start a battle of four in which each enemy has a King, and let the game take a step."""
    match = Match((1, 2, 3, 4), bonus or KingBonus(), population)
    match.holds(100)
    match.counts |= {(player, KING): 1 for player in (2, 3, 4)}
    match.tick()
    return match


def look(match: Match, ticks: int = 4) -> None:
    """Let the script take as many steps as it needs to read everybody's counts."""
    for _ in range(ticks):
        match.tick()


def kill(match: Match, victim: int, *aimed: int) -> None:
    """Let these players kill one of his men each, and take the King away.

    The game counts no kill in the tick in which the King is gone: a match showed it, so no count rises here.
    """
    go_for(match, victim, *aimed)
    gone(match, victim)


def go_for(match: Match, victim: int, *aimed: int) -> None:
    """Let these players kill one of his men each, until the script has seen it."""
    for by in aimed:
        match.strikes(by, victim)
    look(match)


def gone(match: Match, victim: int) -> None:
    """Take the King away, in one tick."""
    match.counts[victim, KING] = 0
    match.tick()


def killers(match: Match) -> list[int | None]:
    """Let the script write its file, and read from it who killed the King of each."""
    match.second(10)
    start = written(1, 100, 0, tuple((team, 1, 0, -1) for team in (1, 2, 3, 4)), version=6)
    content = start[:4] + report.VERSION.to_bytes(4, "little") + start[8:] + match.tail()
    return [each.numbers.get("king_killed_by") for each in report.read(content, 1).players]


def test_the_one_who_fought_him_is_the_killer_though_no_count_rose_with_the_king() -> None:
    match = hunt()
    kill(match, 2, 1)
    kill(match, 4, 3)
    assert killers(match) == [None, 1, None, 3]


def test_where_nobody_fought_him_nobody_is_the_killer() -> None:
    match = hunt()
    kill(match, 2)  # wolves, or he fell with a building
    assert killers(match)[1] == 0


@pytest.mark.parametrize(
    ("men", "named", "counts"),
    [
        ({1: 3, 3: 12, 4: 2}, 3, (12, 3)),
        ({1: 12, 3: 4}, 1, (12, 4)),
        ({1: 1, 3: 1}, 0, (1, 1)),
        ({1: 5, 3: 5, 4: 2}, 0, (5, 5)),
    ],
    ids=["the most of three", "you and another", "one each", "a tie above a third"],
)
def test_of_several_the_one_who_killed_the_most_of_his_is_the_killer(
    men: dict[int, int], named: int, counts: tuple[int, int]
) -> None:
    match = hunt()
    for by, number in men.items():
        match.strikes(by, 2, number)
    look(match)
    gone(match, 2)
    assert killers(match)[1] == named
    fallen = numbers(match)[1]
    assert (fallen["king_aim_most"], fallen["king_aim_second"]) == counts


@pytest.mark.parametrize(("pause", "named"), [(0, 0), (61, 3)], ids=["in the same fight", "long after"])
def test_who_killed_as_many_in_the_same_fight_keeps_another_from_being_named(pause: int, named: int) -> None:
    match = hunt()
    match.strikes(1, 2)
    look(match)
    match.tick(pause)
    kill(match, 2, 3)
    assert killers(match)[1] == named


def test_where_nobody_fought_him_of_late_the_whole_match_counts() -> None:
    match = hunt()
    match.strikes(3, 2, 5)
    match.strikes(1, 2)
    look(match)
    match.tick(300)
    kill(match, 2)  # one shot from afar
    assert killers(match)[1] == 3


def test_a_late_fight_counts_more_than_the_match_before_it() -> None:
    match = hunt()
    match.strikes(3, 2, 50)
    look(match)
    match.tick(300)
    kill(match, 2, 1)
    assert killers(match)[1] == 1


def test_the_king_of_a_player_who_already_fell_has_no_killer() -> None:
    match = hunt()
    match.is_out(2)
    match.tick()
    kill(match, 2, 1)
    assert killers(match)[1] == 0


def test_the_goal_marking_him_out_in_the_same_tick_takes_nothing_from_the_killer() -> None:
    match = hunt()
    go_for(match, 2, 1)
    match.is_out(2)
    gone(match, 2)
    assert killers(match)[1] == 1


def test_what_is_cleared_later_does_not_change_the_killer() -> None:
    match = hunt()
    kill(match, 2, 1)
    kill(match, 2, 3)
    assert killers(match)[1] == 1


def test_the_zeros_of_a_match_that_ended_kill_no_king() -> None:
    match = hunt()
    for player in (1, 2, 3, 4):
        match.leave(player)
        match.counts[player, KING] = 0
    match.tick()
    assert killers(match) == [None, None, None, None]


def held(match: Match, player: int) -> list[float]:
    return [match.counts.get((player, each), 0) for each in (FOOD, WOOD, STONE, GOLD)]


def stocked(match: Match) -> None:
    match.counts |= {(3, FOOD): 50, (4, FOOD): 700, (4, WOOD): 300, (4, STONE): 20, (4, GOLD): 90}
    match.tick()


def test_the_killer_takes_all_that_was_in_stock_and_the_fallen_keeps_nothing() -> None:
    match = hunt(BONUS)
    stocked(match)
    kill(match, 4, 3)  # a computer player gets it like you
    assert held(match, 3) == [750, 300, 20, 90]
    assert held(match, 4) == [0, 0, 0, 0]


@pytest.mark.parametrize("bonus", [None, BONUS], ids=["the bonus off", "nobody to name"])
def test_without_a_bonus_or_a_killer_nothing_changes_hands(bonus: KingBonus | None) -> None:
    match = hunt(bonus)
    stocked(match)
    kill(match, 4, *(() if bonus else (3,)))
    match.tick(600)
    assert (held(match, 3), held(match, 4)) == ([50, 0, 0, 0], [700, 300, 20, 90])
    assert (match.counts.get((3, ROOM), 0), match.counts.get((1, ROOM), 0)) == (0, 0)


def test_each_king_taken_brings_a_trickle_every_minute_from_then_on() -> None:
    match = hunt(BONUS)
    match.tick(100)
    kill(match, 2, 1)
    match.tick(159)
    assert held(match, 1) == [0, 0, 0, 0]
    match.tick(160)
    match.tick(161)
    assert held(match, 1) == [10, 10, 10, 10]
    kill(match, 3, 1)  # at second 161
    match.tick(220)
    match.tick(221)
    assert held(match, 1) == [30, 30, 30, 30]


def test_each_king_raises_the_population_limit_and_no_limit_passes_500() -> None:
    match = hunt(BONUS)
    kill(match, 2, 1)
    assert match.counts[1, ROOM] == 10
    match.counts[1, ROOM] = 295  # from all else that gives room
    kill(match, 3, 1)
    assert match.counts[1, ROOM] == 300  # 200 of the battle and 300 more
    match.counts[4, ROOM] = 400  # a player who took no King
    match.second(20)
    assert match.counts[4, ROOM] == 300


def scenario_triggers(folder: Path, goal: str, bonus: KingBonus) -> list[Trigger]:
    write(Battle(seed=1, mark=1, players=FOUR, goal=goal, king_bonus=bonus), folder / "battle.aoe2scenario")
    return list(opened(folder / "battle.aoe2scenario").trigger_manager.triggers)


def test_who_took_whose_king_stands_in_the_middle_of_the_screen(tmp_path: Path) -> None:
    match = hunt(BONUS)
    kill(match, 2, 4)
    ((variable, killer),) = match.variables.items()
    shown = [
        effect
        for trigger in scenario_triggers(tmp_path, "king", BONUS)
        if [(c.variable, c.quantity) for c in trigger.conditions] == [(variable, killer)]
        for effect in trigger.effects
    ]
    (line,) = shown
    assert (line.effect_type, line.instruction_panel_position) == (DISPLAY_INSTRUCTIONS, PanelLocation.BOTTOM)
    assert line.message.index("Mongols") < line.message.index("Franks")
    effects = [e for t in scenario_triggers(tmp_path, "king", BONUS) for e in t.effects]
    assert not any(e.effect_type == SEND_CHAT for e in effects)


def test_no_line_without_the_bonus(tmp_path: Path) -> None:
    triggers = scenario_triggers(tmp_path, "king", KingBonus())
    assert not any(e.effect_type == DISPLAY_INSTRUCTIONS for t in triggers for e in t.effects)


@pytest.mark.parametrize(("goal", "watched"), [("king", True), ("conquer", False)])
def test_the_kings_are_watched_only_in_a_battle_for_the_king(tmp_path: Path, goal: str, watched: bool) -> None:
    triggers = scenario_triggers(tmp_path, goal, replace(BONUS, line=False))
    script = "\n".join(each.message for each in triggers[0].effects)
    assert ("cKings = true;" in script) is watched


def numbers(match: Match) -> list[dict[str, int]]:
    """Let the script write its file, and give the numbers of each player."""
    match.second(10)
    start = written(1, 100, 0, tuple((team, 1, 0, -1) for team in (1, 2, 3, 4)), version=6)
    content = start[:4] + report.VERSION.to_bytes(4, "little") + start[8:] + match.tail()
    return [dict(each.numbers) for each in report.read(content, 1).players]


def test_a_king_that_somebody_got_later_costs_him_nothing() -> None:
    match = hunt(BONUS)
    match.counts |= {(1, KING): 1, (1, FOOD): 500}  # you had none at the start, and a converted one is yours now
    match.counts[2, KING] = 0
    match.tick()
    kill(match, 1, 3)
    assert match.counts[1, FOOD] == 500
    assert (killers(match)[0], killers(match)[1]) == (None, 0)


def test_a_converted_king_has_no_killer_though_a_soldier_fell_in_that_tick() -> None:
    match = hunt(BONUS)
    stocked(match)
    go_for(match, 4, 3)
    match.counts[3, KING] = 2  # the Goths have the King of the Mongols now
    gone(match, 4)
    assert killers(match)[3] == 0
    assert held(match, 4) == [700, 300, 20, 90]


@pytest.mark.parametrize(("first", "second"), [(2, 3), (3, 2)], ids=["lower number first", "higher number first"])
def test_who_falls_in_the_same_tick_takes_nothing_and_his_stock_goes_to_who_took_him(first: int, second: int) -> None:
    match = hunt(BONUS)
    match.counts |= {(first, FOOD): 100, (second, FOOD): 70}
    match.tick()
    match.strikes(1, first)
    match.strikes(first, second)
    look(match)
    match.counts |= {(first, KING): 0, (second, KING): 0}
    match.tick()
    assert [match.counts.get((player, FOOD), 0) for player in (1, first)] == [100, 0]
    assert [match.counts.get((player, ROOM), 0) for player in (1, first)] == [10, 0]
    assert killers(match)[second - 1] == first  # he did take it


@pytest.mark.parametrize("what", ["kills", "razings"])
def test_what_the_goal_clears_away_is_told_apart(what: str) -> None:
    match = hunt()
    of = {"kills": "Kills", "razings": "Razings"}[what]
    match.counts |= {(1, f"cAttribute{of}"): 7, (1, f"cAttributePlayer2{of}"): 4}
    match.second(5)
    match.is_out(2)  # as the goal marks him, before it clears
    match.second(6)
    match.counts |= {(1, f"cAttribute{of}"): 37, (1, f"cAttributePlayer2{of}"): 34}
    match.second(9)
    you = numbers(match)[0]
    assert you[what] - you[f"{what}_cleared"] == 7


def test_the_report_holds_what_the_taking_of_a_king_did() -> None:
    match = hunt(BONUS)
    match.counts |= {(4, FOOD): 700, (1, FOOD): 50, (1, "cAttributeFoodTotal"): 900}
    match.tick(100)
    kill(match, 4, 1)
    match.tick(101)
    match.tick(160)
    you = numbers(match)[0]
    assert (you["king_stock_before"], you["king_stock_after"]) == (50, 750)
    assert (you["king_gathered_before"], you["king_gathered_after"]) == (900, 900)
    assert (you["king_trickle"], you["population_limit"]) == (10, 210)


def test_room_for_kings_ends_at_the_most_for_each_side_by_its_own_limit() -> None:
    match = hunt(BONUS, population=(100, 200))
    match.counts[1, ROOM] = match.counts[3, ROOM] = 1000
    kill(match, 2, 1)
    kill(match, 4, 3)
    assert (match.counts[1, ROOM], match.counts[3, ROOM]) == (400, 300)


def test_a_king_for_whom_nobody_is_named_is_said_on_the_screen(tmp_path: Path) -> None:
    match = hunt(BONUS)
    kill(match, 2)
    ((variable, value),) = match.variables.items()
    lines = [
        effect.message
        for trigger in scenario_triggers(tmp_path, "king", BONUS)
        if [(c.variable, c.quantity) for c in trigger.conditions] == [(variable, value)]
        for effect in trigger.effects
    ]
    (line,) = lines
    assert "Franks" in line


@pytest.mark.parametrize("way", ["defeated", "gone"])
def test_a_player_who_is_out_takes_no_king_and_the_next_one_does(way: str) -> None:
    match = hunt(BONUS)
    stocked(match)
    match.strikes(3, 4, 12)
    match.strikes(1, 4, 3)
    look(match)
    match.is_out(3) if way == "defeated" else match.leave(3)  # his men stand for some seconds yet
    gone(match, 4)
    assert killers(match)[3] == 1
    assert held(match, 1) == [700, 300, 20, 90]
    assert match.counts.get((3, ROOM), 0) == 0


@pytest.mark.parametrize("call", ["xsGetPlayerUnitIds", "xsGetUnitTargetUnitId", "xsGetUnitOwner"])
def test_the_script_of_a_battle_asks_nothing_of_single_units(call: str) -> None:
    """It did so in every tick, and the game froze in two battles for the King."""
    assert call not in report.script(1, (1, 2, 3, 4), BONUS)
