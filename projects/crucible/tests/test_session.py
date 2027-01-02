import os
import re
from pathlib import Path
from typing import cast

import pytest
from report_files import written

from crucible import game_folder, scenario_file
from crucible.battle import Battle, Player
from crucible.civs.model import Effect
from crucible.field import ENEMY, YOU, Ground, Kind
from crucible.session import SCENARIO, Session
from scenarios.library import opened


def player_folder(folder: Path) -> game_folder.Profile:
    profile = game_folder.Profile(folder)
    profile.scenario(SCENARIO).parent.mkdir(parents=True)
    profile.report(SCENARIO).parent.mkdir(parents=True)
    return profile


def mark_in(profile: game_folder.Profile) -> int:
    """Read the number of the battle out of the scenario, as the game would run it."""
    effects = opened(profile.scenario(SCENARIO)).trigger_manager.triggers[0].effects
    return int(cast("list[str]", re.findall(r"const int cMark = (\d+);", effects[0].message))[0])


def game_writes(profile: game_folder.Profile, mark: int, *match: int) -> None:
    """Write as the script does in a duel. `match` is: you in the game, the enemy in the game, the winner, the second,
    you defeated, the enemy defeated.
    """
    you, enemy, winner, second, *defeated = match
    you_out, enemy_out = defeated
    players = ((1, you, you_out, -1), (2, enemy, enemy_out, -1))
    _ = profile.report(SCENARIO).write_bytes(written(mark, second, winner, players))


def test_a_battle_from_play_to_the_result(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    session = Session(tmp_path)
    assert session.view().outcome == "ready"
    game_writes(profile, 1, 0, 0, 1, 9, 0, 1)  # left over from before

    assert session.play().outcome == "not seen"
    assert not profile.report(SCENARIO).exists()
    mark = mark_in(profile)
    game_writes(profile, mark, 1, 1, 2, 30, 0, 0)
    assert (session.view().outcome, session.view().second) == ("playing", 30)
    _ = profile.report(SCENARIO).write_bytes(b"")  # the game is in the middle of writing
    assert session.view().outcome == "playing"
    game_writes(profile, mark, 0, 0, 1, 600, 0, 1)
    assert session.view().outcome == "won"
    game_writes(profile, mark, 0, 0, 2, 700, 1, 0)  # "Restart" in the game
    assert session.view().outcome == "won"


@pytest.mark.parametrize("last_word", [None, (1, 1)], ids=["no report at all", "no end after a running match"])
def test_a_game_that_stops_reporting_never_counts_as_a_loss(tmp_path: Path, last_word: tuple[int, int] | None) -> None:
    profile = player_folder(tmp_path)
    session = Session(tmp_path)
    _ = session.play()
    if last_word:
        game_writes(profile, mark_in(profile), *last_word, 2, 50, 0, 0)
    assert session.view().outcome in {"not seen", "playing"}
    assert session.play().outcome == "not seen"


def test_a_battle_that_cannot_be_made_says_why_and_keeps_the_old_one(tmp_path: Path) -> None:
    profile = player_folder(tmp_path / "player")
    session = Session(profile.folder)
    _ = session.play()
    _ = profile.folder.rename(tmp_path / "gone")
    view = session.play()
    assert "resources/_common/scenario" in view.error
    assert view.outcome == "not seen"


def test_the_scenario_holds_the_battle(tmp_path: Path) -> None:
    battle = Battle(seed=1, mark=77)
    file = tmp_path / "battle.aoe2scenario"
    scenario_file.write(battle, file)
    scenario_file.write(battle, file)  # over the one that is there
    assert list(tmp_path.iterdir()) == [file]

    scenario = opened(file)
    field = battle.field()
    assert scenario.map_manager.map_size == field.size
    assert scenario.option_manager.victory_condition == 1  # conquest
    assert len(scenario.unit_manager.get_all_units()) == len(field.things)
    assert [(t.conditions[0].source_player, t.effects[0].variable) for t in scenario.trigger_manager.triggers[-2:]] == [
        (1, 0),
        (2, 1),
    ]
    town = field.start(ENEMY)
    (found,) = [u for u in scenario.unit_manager.get_player_units(ENEMY) if u.unit_const == 109]
    assert (found.x, found.y) == (town.x, town.y)
    tree = next(  # one of a forest; a lone tree stands on open ground
        t
        for t in field.things
        if t.kind is Kind.TREE and field.ground[int(t.y) * field.size + int(t.x)] == Ground.FOREST
    )
    assert scenario.map_manager.get_tile(int(tree.x), int(tree.y)).terrain_id == 10  # oak forest
    players = scenario.player_manager.players
    assert scenario.player_manager.active_players == 2
    assert [players[YOU].human, players[ENEMY].human] == [True, False]
    assert (players[YOU].food, players[YOU].gold) == (200, 100)


def test_the_folder_of_the_player_who_played_last_is_taken(tmp_path: Path) -> None:
    games = tmp_path / "Games" / game_folder.GAME
    for name, when in (("0", 3000), ("111", 1000), ("222", 2000), ("notes", 4000)):
        profile = player_folder(games / name)
        state = profile.report("Player").with_suffix(".nfp")
        _ = state.write_bytes(b"")
        os.utime(state, (when, when))
    assert game_folder.find(home=tmp_path).folder == games / "222"


def test_without_a_folder_of_a_player_the_message_says_what_to_do(tmp_path: Path) -> None:
    with pytest.raises(game_folder.NoGameError, match="Start the game once"):
        _ = game_folder.find(home=tmp_path)


def test_a_battle_with_more_units_than_room_is_written_all_the_same(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    many = Effect("start_units", on=("Villager (Male)",), value=20_000)
    battle = Battle(seed=1, mark=5, players=(Player("Britons", 1, (many,)), Player("Franks", 2)))
    view = Session(profile.folder).play(battle=battle)
    assert not view.error
    assert profile.scenario(SCENARIO).exists()


def test_a_report_that_stays_short_of_its_numbers_still_gives_the_result(tmp_path: Path) -> None:
    """A script that could not write all the numbers must not cost the battle. While the game writes, it waits."""
    profile = player_folder(tmp_path)
    session = Session(tmp_path)
    _ = session.play(short=True)
    whole = written(mark_in(profile), 700, 1, ((1, 1, 0, -1), (2, 0, 1, 700)))
    _ = profile.report(SCENARIO).write_bytes(whole[: len(whole) // 2])
    assert session.view().outcome == "not seen"
    assert session.view().outcome == "won"
    assert session.view().players == ()


def test_a_report_is_not_opened_while_the_game_may_still_write_it(tmp_path: Path) -> None:
    profile = player_folder(tmp_path)
    session = Session(tmp_path, settled=60)
    _ = session.play()
    file = profile.report(SCENARIO)
    game_writes(profile, mark_in(profile), 1, 1, 2, 30, 0, 0)
    assert session.view().outcome == "not seen"
    old = file.stat().st_mtime - 61
    os.utime(file, (old, old))
    assert (session.view().outcome, session.view().second) == ("playing", 30)
