"""On every map, nothing but small plants of nobody is gone, and nothing else is changed (4377)."""

import re
from collections.abc import Mapping
from pathlib import Path

import pytest
from mission_reading import MISSIONS

from ror_missions import layout, undergrowth
from ror_missions.comfort import switched_on
from scenarios.library import Scenario

PLANTS = {*undergrowth.SHRUBS, *undergrowth.PATCHES}
RANDOM = re.compile(r"\([0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\)")  # The library's own mark, new in each build.


def _built(name: str, folder: Path, monkeypatch: pytest.MonkeyPatch) -> Scenario:
    """Give the finished scenario as it would be saved. Saving 61 of them twice would take far too long."""
    found: list[Scenario] = []

    def keep(scenario: Scenario, _target: Path) -> None:
        found.append(scenario)

    monkeypatch.setattr(layout, "saved", keep)
    _ = layout.convert(MISSIONS[name], folder, switched_on())
    return found[0]


def _triggers(scenario: Scenario) -> str:
    return RANDOM.sub("", scenario.trigger_manager.get_content_as_string())


def _objects(scenario: Scenario) -> Mapping[int, tuple[int, int, float, float, float, float]]:
    return {
        each.reference_id: (owner, each.unit_const, each.x, each.y, each.z, each.rotation)
        for owner, units in enumerate(scenario.unit_manager.units)
        for each in units
    }


@pytest.mark.parametrize("name", MISSIONS)
def test_only_plants_of_nobody_are_gone(name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    now = _built(name, tmp_path, monkeypatch)
    monkeypatch.setattr(undergrowth, "SPACING", 0)
    before = _built(name, tmp_path, monkeypatch)
    had, has = _objects(before), _objects(now)
    assert has.items() <= had.items()  # Every other object keeps its number, place and owner.
    gone = [had[number] for number in had.keys() - has.keys()]
    assert gone
    assert {(owner, kind in PLANTS) for owner, kind, *_ in gone} == {(0, True)}
    assert _triggers(now) == _triggers(before)
    ground = [[(tile.terrain_id, tile.elevation) for tile in each.map_manager.terrain] for each in (now, before)]
    assert ground[0] == ground[1]
    named = {
        number
        for trigger in now.trigger_manager.triggers
        for each in (*trigger.conditions, *trigger.effects)
        for number in (
            getattr(each, "unit_object", -1),
            getattr(each, "next_object", -1),
            *(getattr(each, "selected_object_ids", None) or ()),
        )
        if number > 0
    }
    assert named <= has.keys()


def test_the_first_yamato_map_is_not_covered_in_plants(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    scenario = _built("yamato-1", tmp_path, monkeypatch)
    plants = [kind for _, kind, *_ in _objects(scenario).values() if kind in PLANTS]
    assert len(plants) < scenario.map_manager.map_size**2 / 2
