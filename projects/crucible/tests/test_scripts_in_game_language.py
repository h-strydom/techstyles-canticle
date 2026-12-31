"""The scripts of a battle, read by the XS checker that comes with the scenario library. It cannot run them."""

import re
import subprocess
import sys
from dataclasses import replace
from importlib.resources import files
from itertools import cycle
from pathlib import Path

import pytest
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none
from melee_battles import battle

from crucible.civs import load as civs
from crucible.give import elite
from crucible.give.commands import commands
from crucible.give.model import Change
from crucible.goals import GOALS
from crucible.king import KingBonus
from crucible.melee import glory, pool
from crucible.melee.battle_of import battle_of
from crucible.melee.model import Chosen, Enemy, Side
from crucible.melee.save import Save
from crucible.melee.yours import Yours, yours
from crucible.mixing.model import Mix, Mixing, Swap
from crucible.mixing.stock import unproven
from crucible.scenario_file import write
from scenarios.library import opened

CHECKER = "dependencies/xs-check/xs-check" + (".exe" if sys.platform == "win32" else "")


def judged(script: Path) -> subprocess.CompletedProcess[str]:
    """Let the checker read a script. A fresh installation holds it as a file that cannot be run, so this is a copy."""
    checker = script.with_name(Path(CHECKER).name)
    _ = checker.write_bytes((files("AoE2ScenarioParser") / CHECKER).read_bytes())
    checker.chmod(0o700)
    return subprocess.run([str(checker), str(script)], capture_output=True, text=True, check=False)


def every(kind: str) -> tuple[Chosen, ...]:
    # "No trees" adds nothing to the script, and cannot stand beside "No Markets".
    modifiers = [each for each in pool.load().modifiers if each.kind.value == kind and each.id != "no_trees"]
    return tuple(Chosen(each.id, each.name, 1, each.points) for each in modifiers)


@pytest.mark.parametrize("goal", ["raze", "king"])
def test_the_script_with_every_modifier_and_eight_players_is_sound(tmp_path: Path, goal: str) -> None:
    others = ("Franks", "Goths", "Teutons", "Japanese", "Chinese", "Persians")
    rolled = replace(
        battle(side=Side.ALLY),
        ally="Turks",
        enemies=tuple(Enemy(civ, every("curse")) for civ in others),
        globals=every("global"),
        boons=every("boon"),
        goal=goal,
    )
    bonus = KingBonus(stock=True, trickle=10, room=10, line=True, draws=1)  # every line that the script can have
    write(replace(battle_of(rolled, pool.load(), 5), king_bonus=bonus), tmp_path / "battle.aoe2scenario")
    effects = opened(tmp_path / "battle.aoe2scenario").trigger_manager.triggers[0].effects
    script = tmp_path / "battle.xs"
    _ = script.write_text("\n".join(each.message for each in effects), encoding="utf-8")

    found = judged(script)
    assert found.returncode == 0, found.stdout


def mine() -> Yours:
    """Give what goes into a battle with a swapped unit, another version of a piece and all that the store sells."""
    swaps = (Swap("britons/longbowman", "franks/throwing_axeman"),)
    mixing = Mixing(civ="Britons", main="Britons", mixes=(Mix("Britons", swaps),), unlocked=("Franks",))
    bought = {each.id: each.top or 20 for each in glory.upgrades().values() if each.can_be_given}
    return glory.with_upgrades(yours(mixing, unproven(civs.load())), Save(upgrades=bought, mastered=tuple(bought)))


# Each number of players and each goal; all 21 pairs take minutes and share one path.
@pytest.mark.parametrize(("players", "goal"), list(zip(range(2, 9), cycle(GOALS), strict=False)), ids=str)
def test_every_size_and_goal_gets_one_sound_script_of_everything(players: int, goal: str, tmp_path: Path) -> None:
    civs_of = ("Franks", "Goths", "Teutons", "Japanese", "Chinese", "Persians", "Turks")
    enemies = tuple(Enemy(civ, every("curse")) for civ in civs_of[: players - 1])
    rolled = replace(
        battle(1), enemies=enemies, globals=every("global"), boons=every("boon"), goal=goal, ally="", side=Side.ALONE
    )
    made = battle_of(rolled, pool.load(), 5, mine())
    write(made, tmp_path / "battle.aoe2scenario")
    scenario = opened(tmp_path / "battle.aoe2scenario")
    said = "\n".join(each.message for each in scenario.trigger_manager.triggers[0].effects)
    script = tmp_path / "battle.xs"
    _ = script.write_text(said, encoding="utf-8")

    found = judged(script)
    assert found.returncode == 0, found.stdout
    assert f"const int cMark = {made.mark};" in said  # the report beside what is given
    assert "const int cCrucibleYours = 100;" in said
    assert "const int cCrucibleLimit = 200;" in said
    caps_of = [scenario.player_manager.players[PlayerId(n)].population_cap for n in range(1, players + 1)]
    assert caps_of == [100, *[200] * (players - 1)]
    # Yours come in this order, age by age: the swapped unit, what was bought, then the modifiers of the battle. What
    # adds to the price of a research comes before all of its age, so that every discount reaches it.
    catalogue = civs.load()
    you = made.players[0]
    wanted = [*you.commands, *(command for effect in you.effects for command in commands(catalogue, effect))]
    for each in you.effects:  # who does without the Elite gets no research of it opened
        if each.do == "no_elite" and (form := catalogue.elite_of(each.on)):
            wanted = elite.never(wanted, form)
    changes = sorted(
        (each for each in wanted if isinstance(each, Change)),
        key=lambda each: (each.age, not (each.effect == "cModifyTech" and each.what.startswith("cAttrAdd"))),
    )
    once = "\n".join(re.findall(r"void crucibleGive1Age\d+Part\d+\(\) \{(.*?)\n\}", said, re.DOTALL))
    given = re.findall(r"xsEffectAmount\((\w+), (\d+), ([^,]+), [-\d.]+, 1(?:, \d+)?\);", once)
    assert given == [(each.effect, str(each.target), each.what) for each in changes]
