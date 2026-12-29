from itertools import combinations
from pathlib import Path

from AoE2ScenarioParser.datasets.object_support import Civilization  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.battle import Battle
from crucible.bench.__main__ import main
from crucible.bench.group import CONTROL, MOST_LINES, Chosen, choose, matches
from crucible.bench.measures import slot
from crucible.bench.plan import load_plan
from crucible.civs.load import load
from crucible.give.script import script
from crucible.give.versions import of_versions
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


def test_each_civilization_of_a_match_has_its_own_control_and_each_match_a_trap(tmp_path: Path) -> None:
    names = ["britons/shepherds:removed", "japanese/yasama:removed", "franks/mounted_hp:removed"]

    assert main(["make", *names, "celts/furor_celtica:normal", "--trap", "--out", str(tmp_path)]) == 0

    (path,) = tmp_path.glob("*.plan.json")
    found = load_plan(path)
    civilizations = dict(found.civilizations)
    assert set(civilizations.values()) == {"BRITONS", "JAPANESE", "FRANKS"}
    for each in found.subjects:
        assert civilizations[each.control] == civilizations[each.player]
        assert each.control not in {other.player for other in found.subjects}
    assert [each.twisted for each in found.subjects].count(True) == 1


def test_what_was_asked_for_first_is_in_the_first_match() -> None:
    catalogue = load()
    every = [choose(catalogue, key, version) for key, piece in catalogue.pieces.items() for version in piece.versions]
    chosen = [each for each in every if isinstance(each, Chosen)]

    found = matches(chosen, lambda each: int(each.key != "japanese/yasama"))

    assert "japanese/yasama" in {v.key for _, versions in found[0].players for v in versions}


def test_every_civilization_that_a_match_can_need_is_known_to_the_scenario() -> None:
    catalogue = load()
    names = [choose(catalogue, key, "removed") for key, piece in catalogue.pieces.items() if piece.slot != "team"]

    for each in names:
        if isinstance(each, Chosen):
            assert each.civilization in Civilization.__members__
