"""What a ruin gave is what it takes, also when a technology was researched in between."""

import re
import subprocess
import sys
from dataclasses import replace
from importlib.resources import files
from pathlib import Path

import pytest

from crucible.battle import Battle, Player
from crucible.civs.model import Effect
from crucible.civs.official import PLAYER_RESOURCES
from crucible.scenario_file import write
from crucible.sites.data import BY_ID
from crucible.sites.script import script
from scenarios.library import opened

UNIT = 40.0  # hit points of the unit that is followed
TECHNOLOGY = 20.0
CHECKER = "dependencies/xs-check/xs-check" + (".exe" if sys.platform == "win32" else "")


def _block(text: str, when: str) -> list[str]:
    body = text.split("void crucibleSite0(", 1)[1]
    return body.split(f"if ({when} > 0) {{", 1)[1].split("}", 1)[0].splitlines()


def _run(lines: list[str], points: float, stored: dict[str, float]) -> float:
    """Do to one unit's hit points what these lines of the script do, taking the first unit that they name."""
    seen: set[str] = set()
    for line in lines:
        if effect := re.search(r"xsEffectAmount\((\w+), \w+, cHitpoints, ([-\d.]+),", line):
            points = points * float(effect[2]) if effect[1] == "cMulAttribute" else points + float(effect[2])
        if share := re.search(r"crucible(Give|Take)Share(\d+)\((\d+), (\d+),", line):
            way, _, _, place = share.groups()
            if seen:
                continue
            seen.add(place)
            if way == "Give":
                stored[place] = points * 0.05
                points += stored[place]
            else:
                points -= stored[place]
    return points


@pytest.mark.parametrize("site", ["siege", "infantry"])
def test_a_technology_while_the_ruin_is_held_keeps_all_it_adds(site: str) -> None:
    text, stored = script([BY_ID[site]], 2), dict[str, float]()
    held = _run(_block(text, "after"), UNIT, stored)
    assert held == pytest.approx(UNIT * 1.05)
    assert _run(_block(text, "before"), held + TECHNOLOGY, stored) == pytest.approx(UNIT + TECHNOLOGY)


def _villager_cost(text: str, player: int) -> float:
    """Give the factor on the food price of a Villager that this player gets for the ruin."""
    cut = text.split("crucibleCut0(int player", 1)[1].split("}\n\n", 1)[0]
    found = re.search(rf"player == {player}\) \{{\s+return \(([\d.]+)\)", cut)
    assert found
    return float(found[1])


def test_the_villager_ruin_stays_within_the_cap_on_discounts(tmp_path: Path) -> None:
    cheap = Effect("times", stat="food_cost", on=("Villager (Male)", "Villager (Female)"), value=0.5)
    cheaper = replace(cheap, value=0.21)
    free = replace(cheap, value=0.05)  # the battle cuts this to what the cap allows
    players = (Player("Britons", 1, (cheaper,)), Player("Goths", 2, (free,)), Player("Franks", 2), Player("Celts", 2))
    battle = Battle(seed=3, mark=1, players=players, kind="arabia-2")

    write(battle, tmp_path / "battle.aoe2scenario", sites=[BY_ID["villagers"]])

    scenario = opened(tmp_path / "battle.aoe2scenario")
    text = "\n".join(each.message for each in scenario.trigger_manager.triggers[0].effects)
    script_file = tmp_path / "battle.xs"
    _ = script_file.write_text(text, encoding="utf-8")
    checker = str(files("AoE2ScenarioParser") / CHECKER)
    assert subprocess.run([checker, str(script_file)], capture_output=True, check=False).returncode == 0
    assert 0.21 * _villager_cost(text, 1) == pytest.approx(0.2)  # you
    assert _villager_cost(text, 2) == pytest.approx(1)  # a computer that is at its end of 90 percent
    assert _villager_cost(text, 3) == pytest.approx(0.9)


def test_the_monument_gives_room_and_never_raises_the_limit_of_the_population(tmp_path: Path) -> None:
    more = Effect("give", stat="population_cap", value=380)  # the 100 that you start with make it 480 of 500
    battle = Battle(seed=3, mark=1, players=(Player("Britons", 1, (more,)), Player("Goths", 2)), kind="arabia-2")

    write(battle, tmp_path / "battle.aoe2scenario", sites=[BY_ID["monument-gold"]])

    scenario = opened(tmp_path / "battle.aoe2scenario")
    text = "\n".join(each.message for each in scenario.trigger_manager.triggers[0].effects)
    limit = re.findall(rf"cModResource, {PLAYER_RESOURCES['population_cap']}, cAttributeAdd, ([-\d.]+),", text)
    assert [float(each) for each in limit] == [380]  # the game holds the room of Houses to this, and the site adds none
    assert "cModResource, cAttributePopulationCap, cAttributeAdd, 50" in text
