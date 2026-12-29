"""The wood of a transport is kept by everybody who lands, and nobody keeps it for good (Babylon 2: no landing)."""

import pytest
from mission_reading import rules

from ror_missions.camps import BUILDINGS, CAPTURED, SCENERY, WALLS
from ror_missions.comfort import switched_on
from ror_missions.conversion import left_out
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import LIGHT, all_settings, numbers, rome_id

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}

LANDERS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if "landing" in his and mission in MISSIONS
]
TRANSPORT = rome_id("Light Transport")
SHIPS = [rome_id(name) for name in ("Scout Ship", "War Galley")]
NOT_ABOARD = ("Light Transport", "Scout Ship", "War Galley")


def _rules(mission: str, number: int) -> list[str]:
    return rules(script_for(wanted(MISSIONS[mission], mission, switched_on()), mission, number))


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_whoever_lands_can_have_a_transport_and_men_to_fill_it(mission: str, number: int) -> None:
    his = all_settings()[mission][str(number)]
    trains = his.get("trains", {})
    assert trains.get("Light Transport")
    counts = numbers("hard", his)
    trained = sum(counts[f"gl-wanted-{place}"] for place, name in enumerate(trains, start=1) if name not in NOT_ABOARD)
    others = BUILDINGS | WALLS | SCENERY | CAPTURED | {*NOT_ABOARD, "Villager", "Transport Ship"}
    things = MISSIONS[mission].players[number - 1].objects
    standing = sum(object_name(each.kind) not in others for each in things if not left_out(each.kind))
    men = trained + standing
    plan = his.get("landing", {})
    assert men - plan.get("guards", 0) >= min(LIGHT, plan.get("size", LIGHT))


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_no_warship_takes_the_wood_of_a_transport_that_is_due(mission: str, number: int) -> None:
    mine = _rules(mission, number)
    for ship in (r for r in mine for kind in SHIPS if f"(train {kind})" in r):
        assert "(wood-amount >= " in ship, ship


@pytest.mark.parametrize(
    ("mission", "number"),
    [each for each in LANDERS if "wood" not in all_settings()[each[0]][str(each[1])].get("landing", {})],
)
def test_the_wood_is_kept_in_stretches_and_only_while_no_transport_stands(mission: str, number: int) -> None:
    mine = _rules(mission, number)
    keeps = [r for r in mine if "(set-goal gl-boat-wood 1)" in r]
    assert keeps
    for rule in keeps:
        assert f"(unit-type-count-total {TRANSPORT} < 1)" in rule
        assert "(up-compare-goal gl-time g:< gl-boat-until)" in rule
