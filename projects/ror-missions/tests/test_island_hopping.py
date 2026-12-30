"""Island Hopping: red trains nothing, so its waves come from the ships of the start alone.

The owner: "Red should not be able to train any units".
"""

import re
from dataclasses import replace

import pytest
from script_model.opponents import LEVELS, opponent
from script_model.play import play
from script_model.state import Assumptions

MAKES = re.compile(r"\((?:up-)?(?:train|research|build)(?:-line)? ")


def test_red_has_no_rule_that_trains_researches_or_builds() -> None:
    text = opponent("yamato-2.2").text
    assert not MAKES.findall(text)


@pytest.mark.parametrize("level", LEVELS)
def test_its_ships_of_the_start_still_attack_and_one_stays(level: str) -> None:
    red = opponent("yamato-2.2")
    ships = sum(name == "War Galley" for _, name, *_ in red.men)
    record = play(red, level, Assumptions())
    sizes = [each.size for each in record.left if each.group == "wave"]
    assert ships == 3
    assert sizes
    assert max(sizes) < ships


@pytest.mark.parametrize(("left", "sails"), [(2, True), (0, False)])
def test_a_dwindling_fleet_sends_what_it_has_and_then_nothing(left: int, sails: bool) -> None:
    """No wave waits for a ship that nobody will train."""
    red = opponent("yamato-2.2")
    galleys = [man for man in red.men if man[1] == "War Galley"]
    lost = galleys[left:]
    record = play(replace(red, men=[man for man in red.men if man not in lost]), "hard", Assumptions())
    assert bool([each for each in record.left if each.group == "wave"]) == sails
