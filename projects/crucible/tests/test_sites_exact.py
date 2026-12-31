"""What a ruin gave is what it takes, in the whole numbers that the game holds."""

import math
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import replace
from importlib.resources import files
from pathlib import Path

import pytest
from xs_run import Game, half_up

from crucible.battle import Battle, Player
from crucible.civs.model import Effect
from crucible.civs.official import PLAYER_RESOURCES
from crucible.scenario_file import write
from crucible.sites import script as sites_script
from crucible.sites.data import BY_ID, SITES
from crucible.sites.script import script
from scenarios.library import opened

UNITS = (35, 36, 42)  # of the siege weapons
CHECKER = "dependencies/xs-check/xs-check" + (".exe" if sys.platform == "win32" else "")


@pytest.mark.parametrize("rounding", [half_up, math.floor], ids=["half up", "cut off"])
@pytest.mark.parametrize("start", [45, 50, 51, 70, 130, 7])
def test_taking_and_losing_a_ruin_over_and_over_changes_nothing(start: int, rounding: Callable[[float], float]) -> None:
    game = Game(script([BY_ID["health-siege"]], 2), rounding)
    game.points.update({(1, unit): start for unit in UNITS})
    for _ in range(10):
        game.hand(0, 1)
        held = [game.hit_points(1, unit) for unit in UNITS]
        assert all(each > start or start < 10 for each in held), held
        game.hand(0, 2)
        game.hand(0, 0)
    assert [game.hit_points(1, unit) for unit in UNITS] == [start] * len(UNITS)


@pytest.mark.parametrize("site", ["health-siege", "health-infantry", "health-villagers"])
def test_a_technology_while_the_ruin_is_held_keeps_all_it_adds(site: str) -> None:
    game = Game(script([BY_ID[site]], 2))
    game.hand(0, 1)
    unit = next(unit for player, unit in game.points if player == 1)
    game.points[1, unit] += 20
    game.hand(0, 2)
    assert game.hit_points(1, unit) == 45 + 20


def test_nothing_is_given_twice_after_a_saved_game_is_loaded() -> None:
    game = Game(script([BY_ID["villagers"], BY_ID["health-siege"], BY_ID["monument-gold"]], 2))
    for site in range(3):
        game.hand(site, 1)
    before = dict(game.points), dict(game.added), game.resources[1, "cAttributePopulationCap"]
    game.load()
    game.second()
    assert (game.points, game.added, game.resources[1, "cAttributePopulationCap"]) == before
    for site in range(3):
        game.hand(site, 2)
    assert game.hit_points(1, UNITS[0]) == 45
    assert not any(value for (player, _, _), value in game.added.items() if player == 1)


def test_a_holder_who_left_holds_nothing_any_more() -> None:
    game = Game(script([BY_ID["villagers"]], 2))
    game.hand(0, 1)
    game.gone.add(1)
    game.second()
    assert game.variables[sites_script.FIRST_GONE] == 1
    assert not any(game.added.values())


def test_the_most_that_one_map_can_hold_fits_into_the_variables() -> None:
    health = sorted((n for n, s in enumerate(SITES) if s.share), key=lambda n: len(script([n], 2)), reverse=True)
    others = [n for n, s in enumerate(SITES) if not s.share and not s.monument]
    held = [BY_ID["monument-gold"], *health[:2], *others][:9]
    game = Game(script(held, 8))
    for site in range(len(held)):
        game.hand(site, 1)
    assert max(game.variables) < 256


@pytest.mark.parametrize("rounding", [half_up, math.floor], ids=["half up", "cut off"])
@pytest.mark.parametrize(("price", "cut", "held_at"), [(50, 45 / 50, 45), (25, 0.9, 23), (50, 1.0, 50), (33, 0.9, 30)])
def test_the_villager_ruin_takes_whole_food_within_the_cap_and_gives_it_back(
    price: int, cut: float, held_at: int, rounding: Callable[[float], float]
) -> None:
    game = Game(script([BY_ID["villagers"]], 2, (cut, cut)), rounding)
    game.points.update({(player, unit): price for player in (1, 2) for unit in (83, 293)})
    for _ in range(10):
        game.hand(0, 1)
        assert [game.hit_points(1, unit) for unit in (83, 293)] == [held_at] * 2
        game.hand(0, 2)
        game.hand(0, 0)
    assert list(game.points.values()) == [price] * 4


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
    text = "\n".join(str(each.message) for each in scenario.trigger_manager.triggers[0].effects)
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
    text = "\n".join(str(each.message) for each in scenario.trigger_manager.triggers[0].effects)
    limit: list[str] = re.findall(
        rf"cModResource, {PLAYER_RESOURCES['population_cap']}, cAttributeAdd, ([-\d.]+),", text
    )
    assert [float(each) for each in limit] == [380]  # the game holds the room of Houses to this, and the site adds none
    assert "cModResource, cAttributePopulationCap, cAttributeAdd, 50" in text
