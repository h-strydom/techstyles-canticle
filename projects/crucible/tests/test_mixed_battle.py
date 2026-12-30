"""The civilization that you mixed is the one that the game gets."""

from itertools import count
from pathlib import Path

import pytest
from mixing_proofs import proven
from test_screen import DUELS, FRANKS
from test_session import player_folder
from test_your_civs import NEW, SHEPHERDS, open_to

from crucible.give.commands import Change
from crucible.melee import save_file
from crucible.melee.save import Save
from crucible.mixing import change, gifts
from crucible.mixing.stock import Stock
from crucible.screen.melee import Melee
from crucible.session import SCENARIO, Session
from scenarios.library import opened


@pytest.fixture(scope="module")
def made_up(tmp_path_factory: pytest.TempPathFactory) -> Stock:
    return proven(tmp_path_factory.mktemp("repository"))


def test_your_version_is_shown_and_played(tmp_path: Path, made_up: Stock) -> None:
    save = change.swap(Save(), made_up, NEW, SHEPHERDS, open_to(made_up, Save(), SHEPHERDS))
    save_file.write(save, tmp_path / "save.json")
    profile = player_folder(tmp_path / "player")
    seeds = count(1)
    melee = Melee(
        Session(profile.folder), FRANKS, DUELS, tmp_path / "save.json", stock=made_up, draw=lambda: next(seeds)
    )

    shown = melee.screen()
    assert (shown.own.name, "1" in shown.own.pieces) == ("Britons", True)
    assert melee.play().state == "waiting"

    scenario = opened(profile.scenario(SCENARIO))
    script = "\n".join(each.message for each in scenario.trigger_manager.triggers[0].effects)
    given = gifts.gifts(made_up, save.mixing, save.mixing.of("Britons"), "normal")
    assert given
    changes = [each for each in given if isinstance(each, Change)]
    assert all(f"xsEffectAmount({c.effect}, {c.target}, {c.what}, {c.value:.6f}, 1);" in script for c in changes)
