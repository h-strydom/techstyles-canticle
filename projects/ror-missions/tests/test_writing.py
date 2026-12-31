"""Who starts with an ally in the Iron Age does not see what the ally sees before he researches Writing himself.

The game gives that age with Writing done, which shows the land of an ally (F-0056). And a trigger that changes resource
50 of a player, even to 0, shows it too (F-0057).
"""

from functools import cache

from ror_missions.comfort import switched_on
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.originals import Original
from scenarios.library import Scenario, blank

WRITING, SHARES_SIGHT, ALLY = 19, 50, 0


@cache
def _built() -> dict[str, tuple[Original, Scenario]]:
    """Give each mission as we want it, with the triggers of its end, which are all that we add for a player."""
    found: dict[str, tuple[Original, Scenario]] = {}
    for mission in all_missions(KEPT):
        name, original, scenario = short_name(mission), load(mission), blank()
        asked = wanted(original, name, switched_on())
        things = [*asked.neutral, *(thing for player in asked.players for thing in player.objects)]
        _ = end(scenario, original, {thing.id: thing.id for thing in things}, name, switched_on())
        found[name] = (asked, scenario)
    return found


def _starts_late_with_an_ally(mission: Original) -> bool:
    (you,) = (player for player in mission.players if player.plays)
    allied = any(
        ALLY in (you.stances[other.number - 1], other.stances[you.number - 1])
        for other in mission.players
        if other is not you
    )
    return you.age == "Iron Age" and allied


def _given_back(scenario: Scenario) -> bool:
    return any(
        getattr(effect, "technology", None) == WRITING and effect.enabled == 1
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
    )


def test_no_mission_touches_the_resource_that_shares_sight() -> None:
    bad = [
        name
        for name, (_, scenario) in _built().items()
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.tribute_list == SHARES_SIGHT
    ]
    assert not bad


def test_who_starts_in_the_iron_age_with_an_ally_starts_without_writing() -> None:
    late = [mission for mission, _ in _built().values() if _starts_late_with_an_ally(mission)]
    assert late
    for mission in late:
        (you,) = (player for player in mission.players if player.plays)
        assert "Writing" in you.switched_off, you.name


def test_who_can_have_a_government_center_can_research_it_again() -> None:
    built = _built()
    assert _given_back(built["yamato-7"][1])  # He has one at the start.
    assert not _given_back(built["yamato-3"][1])  # He never builds, and the owner wants no shared sight there.
