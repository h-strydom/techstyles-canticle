"""Looks over the opponents of all campaigns: can their attacks arrive, and can they reach the ages that they want?

Walls and buildings of the players do not part the land here, because soldiers fight their way through them.
"""

import pytest

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.originals import AGES, Original, Player
from ror_missions.reach import Ground, pieces
from ror_missions.settings import Settings, all_settings
from ror_missions.shores import beaches, camp
from ror_missions.waves import leader

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
OPPONENTS = [(mission, int(number)) for mission, players in all_settings().items() for number in players]
MAKERS = ("Town Center", "Barracks", "Stable", "Archery Range", "Academy", "Siege Workshop")
NO_SOLDIERS = ("Small Wall", "Medium Wall", "Fortified Wall", "Flare", "Flag", "Dock")
# Two buildings of these open an age.
OPENS = {
    "Tool Age": {"Granary", "Storage Pit", "Dock", "Barracks"},
    "Bronze Age": {"Market", "Archery Range", "Stable"},
    "Iron Age": {"Government Center", "Temple", "Siege Workshop", "Academy"},
}


def _land(original: Original) -> list[int]:
    ground = Ground("original", original.width, original.terrain, [(e.kind, e.x, e.y) for e in original.neutral])
    return pieces(ground, "foot")


def _piece(original: Original, land: list[int], x: float, y: float) -> int:
    """Give the piece of land of the tile with land that is nearest to a place."""
    width = original.width
    open_tiles = (place for place, piece in enumerate(land) if piece >= 0)
    return land[min(open_tiles, key=lambda place: (place % width - x) ** 2 + (place // width - y) ** 2)]


def _starts(player: Player, settings: Settings) -> list[tuple[float, float]]:
    """Say where the soldiers of an attack come from: from where he trains them, or from where they stand."""
    if settings.get("trains"):
        his = [thing for thing in player.objects if object_name(thing.kind) in MAKERS]
    else:
        his = [thing for thing in player.objects if object_name(thing.kind) not in NO_SOLDIERS]
    return [(thing.x, thing.y) for thing in his]


def _starts_aboard(original: Original) -> bool:
    """Say whether the person has transports and no building, so that nobody knows where he goes ashore."""
    names = {object_name(thing.kind) for thing in original.players[0].objects}
    return bool(names & {"Light Transport", "Heavy Transport"}) and not names & {*MAKERS, "House"}


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_an_attack_on_foot_has_a_way_on_foot(mission: str, number: int) -> None:
    original, settings = MISSIONS[mission], all_settings()[mission][str(number)]
    attack = settings.get("attack")
    if attack is None or attack.get("how") == "ships":
        return
    if (mission, number) == ("voices-of-babylon-2", 2):
        return  # The Elba Raiders never cross the river, by the rules. The Artifact is brought over it.
    player = original.players[number - 1]
    tour = [(x, y) for x, y in attack.get("tour", [])]
    targets = tour or [leader(original, player, mission).goal]
    land = _land(original)
    mine = {_piece(original, land, x, y) for x, y in _starts(player, settings)}
    for target in targets:
        if tour or "camp" in attack or not _starts_aboard(original):  # He lands where he likes.
            assert _piece(original, land, *target) in mine, f"no way on foot to {target}"


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_a_landing_is_on_the_land_that_it_is_meant_for(mission: str, number: int) -> None:
    original, settings = MISSIONS[mission], all_settings()[mission][str(number)]
    plan = settings.get("landing")
    if plan is None:
        return
    home = plan.get("goal") or list(camp(original))
    named = plan.get("beach")
    player = original.players[number - 1]
    shore = named or beaches(original, player, plan.get("goal"))[0]
    land = _land(original)
    assert _piece(original, land, *shore) == _piece(original, land, home[0], home[1])


# Found in campaigns that are not ours to change here. Each is reported, and this list shrinks when one is repaired.
KNOWN = {
    *(("ascent-of-egypt-10", 2), ("ascent-of-egypt-12", 2), ("the-first-punic-war-2", 3)),
    *(("the-rise-of-rome-1", number) for number in (2, 3, 4, 6)),
    *(("the-rise-of-rome-4", number) for number in (2, 3)),
}
TOWNS = [
    pytest.param(*each, marks=pytest.mark.xfail(strict=True)) if each in KNOWN else pytest.param(*each)
    for each in OPPONENTS
]


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_he_can_reach_the_ages_that_he_wants(mission: str, number: int) -> None:
    town = all_settings()[mission][str(number)].get("town")
    if town is None:
        return
    player = MISSIONS[mission].players[number - 1]
    start = AGES.index(player.age)
    wanted = [AGES.index(age) for age in town.get("ages", {}) if AGES.index(age) > start]
    # A town builds a Storage Pit and a Granary by itself.
    there = {object_name(thing.kind) for thing in player.objects} | set(town.get("builds", {}))
    there |= {"Storage Pit", "Granary"} - set(player.switched_off)
    assert sorted(wanted) == list(range(start + 1, start + 1 + len(wanted))), "an age is left out on the way"
    for age in wanted:
        assert len(there & OPENS[AGES[age]]) >= 2, f"{AGES[age]} needs two of {sorted(OPENS[AGES[age]])}"
