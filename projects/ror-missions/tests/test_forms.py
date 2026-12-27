"""A script asks for a unit by its first form. How it counts the later forms is in test_kind_counts (F-0048)."""

import json
from importlib.resources import files
from typing import cast

import pytest

from ror_missions.settings import all_settings, rome_id

OPPONENTS = [
    (mission, int(number))
    for mission, players in sorted(all_settings().items())
    for number, his in players.items()
    if "trains" in his
]
TREE = cast(
    "dict[str, dict[str, dict[str, object]]]",
    json.loads(files("ror_missions").joinpath("tree.json").read_text(encoding="utf-8")),
)
UPGRADES = [
    (old, new)
    for technology in TREE["techs"].values()
    for old, new in cast("list[list[int]]", technology.get("upgrades", []))
]


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_nobody_asks_for_a_unit_that_only_an_upgrade_gives(mission: str, number: int) -> None:
    """The game refuses to train it by its own id: a Dock that was asked for a Trireme stood idle."""
    only_by_upgrade = {new for _, new in UPGRADES}
    trains = all_settings()[mission][str(number)].get("trains", {})
    assert not {name for name in trains if rome_id(name) in only_by_upgrade}
