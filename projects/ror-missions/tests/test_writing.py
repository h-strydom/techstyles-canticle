"""Who starts with an ally in the Iron Age does not see what the ally sees before he researches Writing himself.

The game gives that age with Writing done, which shows the land of an ally (F-0056). And a trigger that changes resource
50 of a player, even to 0, shows it too (F-0057).
"""

from dataclasses import replace
from functools import cache
from typing import NamedTuple

from ror_missions.campaigns import Mission
from ror_missions.comfort import switched_on
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.originals import Player
from scenarios.library import blank

WRITING, SHARES_SIGHT, ALLY = 19, 50, 0


class _Built(NamedTuple):
    """What these tests ask of one mission. The whole mission stays out: all of them at once take a gigabyte."""

    players: tuple[Player, ...]
    touches_sight: bool
    gives_writing_back: bool


def _build(mission: Mission) -> _Built:
    original, name, scenario = load(mission), short_name(mission), blank()
    asked = wanted(original, name, switched_on())
    things = [*asked.neutral, *(thing for player in asked.players for thing in player.objects)]
    _ = end(scenario, original, {thing.id: thing.id for thing in things}, name, switched_on())
    effects = [effect for trigger in scenario.trigger_manager.triggers for effect in trigger.effects]
    return _Built(
        tuple(replace(player, objects=()) for player in asked.players),
        any(effect.tribute_list == SHARES_SIGHT for effect in effects),
        any(getattr(effect, "technology", None) == WRITING and effect.enabled == 1 for effect in effects),
    )


@cache
def _built() -> dict[str, _Built]:
    """Give each mission as we want it, with the triggers of its end, which are all that we add for a player."""
    return {short_name(mission): _build(mission) for mission in all_missions(KEPT)}


def _starts_late_with_an_ally(mission: _Built) -> bool:
    (you,) = (player for player in mission.players if player.plays)
    allied = any(
        ALLY in (you.stances[other.number - 1], other.stances[you.number - 1])
        for other in mission.players
        if other is not you
    )
    return you.age == "Iron Age" and allied


def test_no_mission_touches_the_resource_that_shares_sight() -> None:
    assert not [name for name, mission in _built().items() if mission.touches_sight]


def test_who_starts_in_the_iron_age_with_an_ally_starts_without_writing() -> None:
    late = [mission for mission in _built().values() if _starts_late_with_an_ally(mission)]
    assert late
    for mission in late:
        (you,) = (player for player in mission.players if player.plays)
        assert "Writing" in you.switched_off, you.name


def test_who_can_have_a_government_center_can_research_it_again() -> None:
    built = _built()
    assert built["yamato-7"].gives_writing_back  # He has one at the start.
    assert not built["yamato-3"].gives_writing_back  # He never builds, and the owner wants no shared sight there.
