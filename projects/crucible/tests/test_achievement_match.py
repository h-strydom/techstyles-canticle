"""The test matches of the achievements are written, and each tries what its name says."""

from pathlib import Path

from crucible.achievement_match import main
from scenarios.library import opened

RELIC, CARRIER = 285, 286


def test_each_match_is_written(tmp_path: Path) -> None:
    assert main(["--out", str(tmp_path)]) == 0
    assert len(list(tmp_path.glob("*.aoe2scenario"))) == 3


def test_the_count_match_tells_free_carried_and_held_apart(tmp_path: Path) -> None:
    assert main(["--out", str(tmp_path)]) == 0
    units = opened(tmp_path / "canticle-crucible-relic-count.aoe2scenario").unit_manager
    free = [each for each in units.get_player_units(0) if each.unit_const == RELIC]
    carried = [each for each in units.get_player_units(1) if each.unit_const == CARRIER]
    assert (len(free), len(carried)) == (2, 2)
    assert len({(each.x, each.y) for each in (*free, *carried)}) == 4
