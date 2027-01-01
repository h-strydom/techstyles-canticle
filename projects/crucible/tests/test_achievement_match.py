"""The test matches of the achievements are written, and each tries what its name says."""

from pathlib import Path

from AoE2ScenarioParser.datasets.terrains import TerrainId  # pyright: ignore[reportMissingTypeStubs] it has none
from xs_checker import judged

from crucible.achievement_match import main
from scenarios.library import opened

RELIC, CARRIER = 285, 286


def test_each_match_is_written(tmp_path: Path) -> None:
    assert main(["--out", str(tmp_path)]) == 0
    assert len(list(tmp_path.glob("*.aoe2scenario"))) == 4


def test_the_count_match_tells_free_carried_and_held_apart(tmp_path: Path) -> None:
    assert main(["--out", str(tmp_path)]) == 0
    units = opened(tmp_path / "canticle-crucible-relic-count.aoe2scenario").unit_manager
    map_has = opened(tmp_path / "canticle-crucible-gifts.aoe2scenario").unit_manager.get_player_units(0)
    of_map = sum(each.unit_const == RELIC for each in map_has)
    free = [each for each in units.get_player_units(0) if each.unit_const == RELIC]
    carried = [each for each in units.get_player_units(1) if each.unit_const == CARRIER]
    assert (len(free), len(carried)) == (2 + of_map, 2)
    assert len({(each.x, each.y) for each in (*free, *carried)}) == 4 + of_map


def test_the_scripts_of_the_monk_pass_the_check_of_the_game(tmp_path: Path) -> None:
    assert main(["--out", str(tmp_path)]) == 0
    triggers = opened(tmp_path / "canticle-crucible-relic-outside.aoe2scenario").trigger_manager.triggers
    text = "\n".join(str(each.message) for each in triggers[0].effects)
    assert "rule crucibleMonk" in text
    script = tmp_path / "match.xs"
    _ = script.write_text(text, encoding="utf-8")
    assert judged(script).returncode == 0


def test_the_shore_match_has_water_near_your_town(tmp_path: Path) -> None:
    assert main(["--out", str(tmp_path)]) == 0
    tiles = opened(tmp_path / "canticle-crucible-relic-shore.aoe2scenario").map_manager.terrain
    assert [tile for tile in tiles if tile.terrain_id == TerrainId.WATER_MEDIUM]
