"""The scripts of a battle, read by the XS checker that comes with the scenario library. It cannot run them."""

import subprocess
import sys
from dataclasses import replace
from importlib.resources import files
from pathlib import Path

from melee_battles import battle

from crucible.melee import pool
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Chosen, Enemy, Side
from crucible.scenario_file import write
from scenarios.library import opened

CHECKER = "dependencies/xs-check/xs-check" + (".exe" if sys.platform == "win32" else "")


def every(kind: str) -> tuple[Chosen, ...]:
    # "No trees" adds nothing to the script, and cannot stand beside "No Markets".
    modifiers = [each for each in pool.load().modifiers if each.kind.value == kind and each.id != "no_trees"]
    return tuple(Chosen(each.id, each.name, 1, each.points) for each in modifiers)


def test_the_script_with_every_modifier_and_eight_players_is_sound(tmp_path: Path) -> None:
    civs = ("Franks", "Goths", "Teutons", "Japanese", "Chinese", "Persians")
    rolled = replace(
        battle(side=Side.ALLY),
        ally="Turks",
        enemies=tuple(Enemy(civ, every("curse")) for civ in civs),
        globals=every("global"),
        boons=every("boon"),
        goal="raze",
    )
    write(battle_of(rolled, pool.load(), 5), tmp_path / "battle.aoe2scenario")
    effects = opened(tmp_path / "battle.aoe2scenario").trigger_manager.triggers[0].effects
    script = tmp_path / "battle.xs"
    _ = script.write_text("\n".join(each.message for each in effects), encoding="utf-8")

    checker = str(files("AoE2ScenarioParser") / CHECKER)
    found = subprocess.run([checker, str(script)], capture_output=True, text=True, check=False)
    assert found.returncode == 0, found.stdout
