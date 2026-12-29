from itertools import combinations
from pathlib import Path

from crucible.battle import Battle
from crucible.bench.__main__ import main
from crucible.bench.group import CONTROL, MOST_LINES, Chosen, choose, matches
from crucible.bench.measures import slot
from crucible.bench.plan import load_plan
from crucible.civs.load import load
from crucible.give.commands import of_versions
from crucible.give.script import script
from crucible.scenario_file import write
from scenarios.library import opened


def test_no_player_gets_two_versions_that_touch_the_same_number() -> None:
    catalogue = load()
    every = [choose(catalogue, key, version) for key, piece in catalogue.pieces.items() for version in piece.versions]
    chosen = [each for each in every if isinstance(each, Chosen)]
    found = matches(chosen)

    assert sum(len(versions) for match in found for _, versions in match.players) == len(chosen)
    for match in found:
        assert CONTROL not in [player for player, _ in match.players]
        assert sum(2 * len(v.measures) for _, versions in match.players for v in versions) <= MOST_LINES
        for _, versions in match.players:
            for one, other in combinations(versions, 2):
                assert {slot(m.key) for m in one.measures}.isdisjoint(slot(m.key) for m in other.measures)


def test_make_writes_a_scenario_and_a_plan_and_says_what_it_cannot(tmp_path: Path) -> None:
    assert main(["make", "britons/shepherds:normal", "britons/longbowman:normal", "--out", str(tmp_path)]) == 0

    assert (tmp_path / "canticle-bench-1.aoe2scenario").is_file()
    assert [each.key for each in load_plan(tmp_path / "canticle-bench-1.plan.json").subjects] == ["britons/shepherds"]
    assert "britons/longbowman" in (tmp_path / "not-measurable.txt").read_text(encoding="utf-8")


def test_each_player_gets_only_his_own_commands() -> None:
    catalogue = load()
    commands = of_versions(catalogue, [("britons/shepherds", "normal")])
    text = script({3: commands}, {3: (10, 10)})

    assert text.count("xsEffectAmount(") == len(commands)
    assert all(line.endswith(", 3);") for line in text.splitlines() if "xsEffectAmount(" in line)


def test_a_battle_gives_its_pieces_with_the_same_script(tmp_path: Path) -> None:
    path = tmp_path / "battle.aoe2scenario"
    write(Battle(seed=1, mark=1, pieces=(("britons/shepherds", "normal"),)), path)
    scenario = opened(path)
    said = "".join(effect.message for trigger in scenario.trigger_manager.triggers for effect in trigger.effects)

    assert "crucibleGive" in said
    assert "cMulAttribute" in said
