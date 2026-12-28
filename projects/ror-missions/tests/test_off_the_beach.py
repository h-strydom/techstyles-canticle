"""No ship of his lies at a beach where his men go ashore, and the landed look around when they see nothing of yours.

Seen in I Shall Return on Hard on 2026-12-28: a War Galley of the escort lay across the only way out of the beach, and
the crew stood there for over five minutes. Later nine men stood where they had been sent, with four villagers 10 to 13
tiles away, out of their sight.
"""

import math
import re

import pytest
from mission_reading import MISSIONS
from test_landed import BABYLON, BUILDING, ERRAND, IDLE, LANDINGS, VILLAGER, Man, Place, Shore

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.reach import Ground, pieces
from ror_missions.settings import all_settings
from ror_missions.waves import leader

FAR = 9  # Tiles from a beach at most for the escort.
CLEAR = 6  # Tiles from a beach: half a hull of 3, the 2 tiles where men stand, and the first 2 of their way inland.
MOVING = 600  # What `object-data-action` says of one who walks.
ESCORTS = [(m, n) for m, n in LANDINGS if all_settings()[m][str(n)].get("landing", {}).get("escort")]
SEAFARERS = [(m, n) for m, n in LANDINGS if all_settings()[m][str(n)].get("attack", {}).get("how") == "ships"]


def _places(text: str, name: str) -> list[Place]:
    across, down = (
        [int(str(found[1])) for found in re.finditer(rf"\(set-goal {name}-{axis} (\d+)\)", text)] for axis in "xy"
    )
    return list(zip(across, down, strict=True))


def _clear(mission: str, number: int, name: str) -> None:
    original = load(MISSIONS[mission])
    text = script_for(original, mission, number)
    size = original.width
    things = [*original.neutral, *(each for one in original.players for each in one.objects)]
    water = pieces(Ground("original", size, original.terrain, [(t.kind, t.x, t.y) for t in things]), "ship")
    found = _places(text, name)
    assert found
    for x, y in found:
        assert min(math.dist((x, y), beach) for beach in _places(text, "gl-beach")) >= CLEAR
        # Water all around it, so that no hull there reaches over land.
        assert all(water[down * size + across] >= 0 for down in range(y - 1, y + 2) for across in range(x - 1, x + 2))


@pytest.mark.parametrize(("mission", "number"), ESCORTS)
def test_the_escort_has_its_place_off_the_beach(mission: str, number: int) -> None:
    _clear(mission, number, "gl-water")
    text = script_for(load(MISSIONS[mission]), mission, number)
    assert "(up-target-point gl-beach-x 19 " not in text  # No attack-move to the beach itself.
    assert "(up-target-point gl-dest-x 19 " in text


@pytest.mark.parametrize(("mission", "number"), SEAFARERS)
def test_waves_of_ships_wait_where_they_did(mission: str, number: int) -> None:
    """Nobody has seen a barred beach there, and farther out they would notice the person later."""
    original = load(MISSIONS[mission])
    player = original.players[number - 1]
    assert _places(script_for(original, mission, number), "gl-camp") == [leader(original, player, mission).goal]


@pytest.mark.parametrize(("mission", "number"), ESCORTS)
def test_the_escort_waits_near_its_beach(mission: str, number: int) -> None:
    """In Coup it waited 25 tiles away, where it guards nothing."""
    text = script_for(load(MISSIONS[mission]), mission, number)
    for beach, place in zip(_places(text, "gl-beach"), _places(text, "gl-water"), strict=True):
        assert math.dist(beach, place) <= FAR


@pytest.mark.parametrize(("mission", "number"), ESCORTS)
def test_a_ship_that_lies_at_the_beach_with_nothing_of_yours_there_moves_off(mission: str, number: int) -> None:
    text = script_for(load(MISSIONS[mission]), mission, number)
    (order,) = (rule for rule in text.split("(defrule") if "(up-target-point gl-water-x 1 " in rule)
    assert "(up-find-local c: 922 " in order
    assert "(up-remove-objects 1 5 != -1)" in order  # Whoever does something stays.
    assert "(up-compare-goal gl-found-others < 1)" in order


def _way(start: Place, end: Place) -> list[Place]:
    """Give places on the way from one place to another."""
    (x, y), (to_x, to_y) = start, end
    return [(round(x + (to_x - x) * step / 20), round(y + (to_y - y) * step / 20)) for step in range(21)]


def test_who_sees_nothing_of_yours_looks_around() -> None:
    """The villagers stood 10 to 13 tiles from where the landed were sent."""
    man = Man((80, 80))
    shore = Shore(man, mission=BABYLON)
    places = list[Place]()
    passed = list[Place]()  # An attack-move takes up what he sees on the way.
    for _ in range(9):
        places.append(shore.turn()[0][-1])
        passed += _way(man.at, places[-1])
        man.at = places[-1]
    assert places[0] == (80, 80)  # The goal itself first.
    assert len(set(places)) >= 5
    assert min(math.dist(place, (90, 74)) for place in passed) <= 7  # So near they are seen.
    shore.yours = {VILLAGER: [(90, 74)]}
    assert shore.turn()[0] == [(90, 74)]


def test_a_thrower_is_told_to_attack_as_far_as_a_wave_tells_one() -> None:
    shore = script_for(load(MISSIONS[BABYLON]), BABYLON, 2)
    assert set(re.findall(r"\(up-filter-distance c: -1 c: (1[24])\)", shore)) == {"14"}


def test_one_who_has_arrived_and_never_reads_idle_takes_your_town_center() -> None:
    """Seen on 2026-12-28 from 15:50 to 18:47: at (78, 79) to (78, 81) he read 600 at every look, and never -1.

    Your Town Center stood 9 tiles from him, and your villagers 11 to 14 tiles.
    """
    man = Man((78, 80), action=MOVING)
    shore = Shore(man, mission=BABYLON)
    shore.yours = {BUILDING: [(69, 82)]}
    assert shore.turn()[0] == [(69, 82)]  # And no order to the goal, which kept him from standing.
    man.at, man.action = (69, 82), IDLE
    shore.yours = {}  # Your town has fallen, and the villagers are out of his sight.
    villagers = [(88, 74), (91, 74)]
    for _ in range(12):
        there = shore.turn()[0][-1]
        way, man.at = _way(man.at, there), there
        if seen := [each for each in villagers if min(math.dist(each, tile) for tile in way) <= 7]:
            shore.yours = {VILLAGER: seen}
            break
    assert shore.turn()[0][-1] in villagers


def test_one_who_is_still_on_his_way_keeps_the_order_to_the_goal() -> None:
    man = Man((66, 86), action=MOVING)
    shore = Shore(man, mission=BABYLON)
    shore.yours = {BUILDING: [(69, 82)]}
    assert shore.turn()[0] == [(80, 80)]
    assert man.flag != ERRAND


def test_the_crew_walks_to_one_place_together() -> None:
    """Sent to another place each time somebody stood, they went off in ones and twos."""
    first, second = Man((80, 80)), Man((80, 80), action=MOVING, flag=ERRAND)
    shore = Shore(first, second, mission=BABYLON)
    place = shore.turn()[0][-1]
    first.action = MOVING
    first.at = (75, 80)  # On his way.
    second.action = IDLE
    second.at = (70, 70)
    assert shore.turn()[1][-1] == place
    first.at, second.action = place, MOVING
    first.action = IDLE
    assert shore.turn()[0][-1] != place  # Reached: on to the next.


def test_a_place_that_nobody_reaches_is_given_up_after_a_minute() -> None:
    man = Man((80, 90), flag=ERRAND)
    shore = Shore(man, mission=BABYLON)
    places = [shore.turn()[0][-1] for _ in range(4)]
    assert places[:3] == [places[0]] * 3
    assert places[3] != places[0]
