from pathlib import Path

import pytest

from scenarios.library import blank, fields_of, new_line, opened, saved, stored_in
from scenarios.rome import Seat, Spot, for_rome, lay, place, set_stance, set_up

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
    assert (victory["ruins"], victory["artifacts_required"]) == (10, 0)


def test_seats_players_and_places_objects(tmp_path: Path) -> None:
    path = tmp_path / "rome.aoe2scenario"
    scenario = for_rome(20, SEATS, friends=[(2, 3)])
    number = place(scenario, 2, 281, Spot(4.5, 5.5, 1, 0.5))
    new_line(scenario, "So far: <Relics Captured, 1>")
    saved(scenario, path)
    again = opened(path)
    you, town, friend = again.player_manager.players[1:4]
    assert [player.active for player in again.player_manager.players[1:5]] == [True, True, True, False]
    assert (you.human, you.food, you.tribe_name, you.civilization) == (True, 300, "You", "HITTITE-CIV")
    assert (town.human, town.wood, town.ai_script) == (False, 70, "; ours\n")
    assert [(each.diplomacy or [])[:3] for each in (you, town, friend)] == [[3, 3, 3], [3, 3, 0], [3, 0, 3]]
    (unit,) = again.unit_manager.units[2]
    assert (unit.reference_id, unit.unit_const) == (number, 281)
    assert (unit.x, unit.y, unit.z, unit.rotation) == (4.5, 5.5, 1, 0.5)
    assert number > 0
    (line,) = again.trigger_manager.triggers
    assert (line.display_on_screen, line.short_description) == (1, "So far: <Relics Captured, 1>")


def test_writes_the_rest_of_a_seat(tmp_path: Path) -> None:
    seat = Seat("You", "ROMAN-CIV", True, 1, 2, 3, 4, "", False, 3, 50, (49,), (102, 103))
    scenario = for_rome(20, [seat, SEATS[1]])
    set_stance(scenario, 1, 2, 1)
    saved(scenario, tmp_path / "rome.aoe2scenario")
    you, town = opened(tmp_path / "rome.aoe2scenario").player_manager.players[1:3]
    assert (you.food, you.wood, you.gold, you.stone) == (1, 2, 3, 4)
    assert (you.starting_age, you.population_cap) == (5, 50)
    assert (you.disabled_buildings, you.disabled_techs) == ([49], [102, 103])
    assert ((you.diplomacy or [])[1], (town.diplomacy or [])[0]) == (1, 3)


def test_lays_every_tile(tmp_path: Path) -> None:
    scenario = for_rome(20, SEATS)
    lay(scenario, [number % 7 for number in range(400)], [number % 5 for number in range(400)])
    saved(scenario, tmp_path / "rome.aoe2scenario")
    tiles = opened(tmp_path / "rome.aoe2scenario").map_manager.terrain
    assert [(tile.terrain_id, tile.elevation) for tile in tiles] == [(n % 7, n % 5) for n in range(400)]
    with pytest.raises(ValueError, match="shorter"):
        lay(scenario, [0], [0])


def test_refuses_seats_that_the_game_would_fill_itself() -> None:
    with pytest.raises(ValueError, match="needs a script"):
        _ = for_rome(20, [Seat("Nobody", "GREEK-CIV")])
    with pytest.raises(ValueError, match="not 9"):
        _ = for_rome(20, [SEATS[0]] * 9)
    with pytest.raises(ValueError, match="not 0"):
        _ = for_rome(20, [])


def test_a_player_can_have_no_ai_at_all(tmp_path: Path) -> None:
    saved(for_rome(20, [SEATS[0], Seat("Garrison", "ROMAN-CIV", without_ai=True)]), tmp_path / "rome.aoe2scenario")
    garrison = opened(tmp_path / "rome.aoe2scenario").player_manager.players[2]
    assert (garrison.human, garrison.ai_type) == (False, 2)
    # The library writes what the editor writes for "None": one rule that does nothing.
    assert garrison.ai_script.count("defrule") == 1


def test_two_players_of_one_name_keep_their_own_scripts() -> None:
    """The game finds a script by its name. Two players called Babylon got the same one, and a city left its walls."""
    seats = [Seat("You", "HITTITE-CIV", human=True), *(Seat("Babylon", "BABYLONIAN-CIV", script=each) for each in "ab")]
    players = for_rome(120, seats).player_manager.players
    assert [(players[number].tribe_name, players[number].ai_script) for number in (2, 3)] == [
        ("Babylon", "a"),
        ("Babylon", "b"),
    ]
    assert players[2].personality != players[3].personality


def test_sets_up_an_empty_scenario_of_aoe2_too() -> None:
    scenario = blank()
    set_up(scenario, 48, [Seat("One", "", human=True), Seat("Two", "", without_ai=True)])
    assert scenario.map_manager.map_size == 48
    assert scenario.player_manager.active_players == 2
    assert scenario.player_manager.players[2].tribe_name == "Two"
