"""A script asks for a unit by its first form, and counts it in every form that it can grow into."""

import json
import re
from importlib.resources import files
from typing import cast

import pytest
from mission_reading import rules

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings, rome_id

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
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


def _later(kind: int) -> set[int]:
    found = {new for old, new in UPGRADES if old == kind}
    return found.union(*(_later(each) for each in found))


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_nobody_asks_for_a_unit_that_only_an_upgrade_gives(mission: str, number: int) -> None:
    """The game refuses to train it by its own id: a Dock that was asked for a Trireme stood idle."""
    only_by_upgrade = {new for _, new in UPGRADES}
    trains = all_settings()[mission][str(number)].get("trains", {})
    assert not {name for name in trains if rome_id(name) in only_by_upgrade}


def _counted(text: str, standing: dict[int, int]) -> dict[str, int]:
    """Run the rules that count the units, with so many of each kind."""
    goals = dict[str, int]()
    for rule in rules(text):
        facts, _, actions = rule.partition("=>")
        if facts.split() != ["(true)"]:
            continue
        for line in re.finditer(r"\((up-get-fact unit-type-count-total|up-modify-goal) ([^()]*)\)", actions):
            words = str(line[2]).split()
            if words[0] == "villager":
                continue
            if line[1] != "up-modify-goal":
                goals[words[1]] = standing.get(int(words[0]), 0)
            elif words[1] == "g:+" and words[0].startswith("gl-count-"):
                goals[words[0]] += goals[words[2]]
    return goals


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_the_limit_counts_every_later_form(mission: str, number: int) -> None:
    """The Spartans ask for 5 Scout Ships, and theirs become Triremes: 5 of those are enough."""
    text = script_for(load(MISSIONS[mission]), mission, number)
    for place, name in enumerate(all_settings()[mission][str(number)].get("trains", {}), start=1):
        first = rome_id(name)
        for form in (first, *sorted(_later(first))):
            assert _counted(text, {first: 1, form: 5})[f"gl-count-{place}"] == (5 if form == first else 6), form
