"""What is bought while the run takes its time stays bought: a roll, the writing of a battle, a result."""

from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest
from report_files import written
from test_doors import answer
from test_joined import Game

from crucible.run import crown, progress
from crucible.screen import run as screen_run
from crucible.session import SCENARIO

_UPGRADES = {"lives": 1, "retheme": 1}


def _buying_meanwhile(monkeypatch: pytest.MonkeyPatch, game: Game, owner: object, name: str) -> None:
    """Make a step slow enough that the player buys a level before it is done."""
    real = cast("Callable[..., object]", getattr(owner, name))
    bought: list[object] = []

    def slow(*given: object, **named: object) -> object:
        found = real(*given, **named)
        if not bought:
            bought.append(answer(lambda: game.table.buy_crown("lives")))
        return found

    monkeypatch.setattr(owner, name, slow)


def _game(folder: Path, monkeypatch: pytest.MonkeyPatch) -> Game:
    return Game(folder, monkeypatch, 1, _UPGRADES, purse={"crowns": 30})


def _kept(game: Game) -> None:
    save = game.save()
    assert save.upgrades["lives"] == 2
    assert save.purse["crowns"] < 30


def test_a_level_bought_while_the_run_is_rolled_stays(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    game = _game(tmp_path, monkeypatch)
    _buying_meanwhile(monkeypatch, game, progress, "open_run")

    _ = game.table.run_page()

    _kept(game)
    run = game.save().run
    assert run
    assert run.upgrades["lives"] == 2  # rolled with what he has by now


def test_a_level_bought_while_another_theme_is_rolled_stays(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    game = _game(tmp_path, monkeypatch)
    _ = game.table.run_page()
    _buying_meanwhile(monkeypatch, game, crown, "retheme")

    _ = game.table.run_crown("retheme", "")

    _kept(game)
    run = game.save().run
    assert run
    assert run.rethemes == 1


def test_a_level_bought_while_the_battle_is_written_anew_stays(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    game = _game(tmp_path, monkeypatch)
    _ = game.table.run_page()
    _ = game.table.run_play()
    run = game.save().run
    assert run
    enemies = len(run.battles[run.stage].enemies)
    players = [(1, 0, 0, -1), *((number + 2, 1, 0, -1) for number in range(enemies))]
    _ = game.profile.report(SCENARIO).write_bytes(written(run.mark, 600, 0, players))
    assert game.table.run_match()["state"] == "void"
    _buying_meanwhile(monkeypatch, game, screen_run, "battle_of")

    said = game.table.run_again()  # unlike Play, this does not hold the lock of the desk

    assert said["state"] == "waiting", said
    _kept(game)
    run = game.save().run
    assert run
    assert run.mark


def test_a_level_bought_while_a_result_is_counted_stays(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    game = _game(tmp_path, monkeypatch)
    _ = game.table.run_page()
    _buying_meanwhile(monkeypatch, game, progress, "settle")

    game.win("hard")

    _kept(game)
    assert game.save().run_battles
