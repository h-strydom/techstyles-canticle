from pathlib import Path

import pytest

from scenarios.library import fields_of, new_line, new_number, opened, saved, stored_in
from scenarios.rome import Seat, for_rome, place

SEATS = [
    Seat("You", "HITTITE-CIV", human=True, food=300),
    Seat("Town", "ASSYRIAN-CIV", wood=70, script="; ours\n"),
    Seat("Friend", "GREEK-CIV", script="; ours too\n"),
]


def test_writes_the_marks_of_return_of_rome(tmp_path: Path) -> None:
    path = tmp_path / "rome.aoe2scenario"
    saved(for_rome(20, SEATS), path)
    stored = stored_in(path).sections
    header = fields_of(stored["FileHeader"])
    assert (header["unknown_value_2"], header["amount_of_unknown_numbers"]) == (2, 1)
    assert header["unknown_numbers"] == [11]
    assert fields_of(stored["DataHeader"])["unknown"] == bytes(9)
    victory = fields_of(stored["GlobalVictory"])
    assert (victory["mode"], victory["conquest_required"], victory["all_custom_conditions_required"]) == (4, 0, 1)


def test_seats_players_and_places_objects(tmp_path: Path) -> None:
    path = tmp_path / "rome.aoe2scenario"
    scenario = for_rome(20, SEATS, friends=[(2, 3)])
    number = place(scenario, 2, 281, 4.5, 5.5)
    variable = new_number(scenario, "count")
    new_line(scenario, "So far: <count>")
    saved(scenario, path)
    again = opened(path)
    you, town, friend = again.player_manager.players[1:4]
    assert [player.active for player in again.player_manager.players[1:5]] == [True, True, True, False]
    assert (you.human, you.food, you.tribe_name, you.civilization) == (True, 300, "You", "HITTITE-CIV")
    assert (town.human, town.wood, town.ai_script) == (False, 70, "; ours\n")
    assert [(each.diplomacy or [])[:3] for each in (you, town, friend)] == [[3, 3, 3], [3, 3, 0], [3, 0, 3]]
    (unit,) = again.unit_manager.units[2]
    assert (unit.reference_id, unit.unit_const, unit.x, unit.y) == (number, 281, 4.5, 5.5)
    assert number > 0
    assert [(each.variable_id, each.name) for each in again.trigger_manager.variables] == [(variable, "count")]
    (line,) = again.trigger_manager.triggers
    assert (line.display_on_screen, line.short_description) == (1, "So far: <count>")


def test_refuses_seats_that_the_game_would_fill_itself() -> None:
    with pytest.raises(ValueError, match="needs a script"):
        _ = for_rome(20, [Seat("Nobody", "GREEK-CIV")])
    with pytest.raises(ValueError, match="not 9"):
        _ = for_rome(20, [SEATS[0]] * 9)
    with pytest.raises(ValueError, match="not 0"):
        _ = for_rome(20, [])
