"""Starts you without Writing where the game would give it to you, and you have an ally.

A start in the Iron Age comes with Writing done, also without a Government Center, and then you see what your ally sees
(F-0056). Switched off in your options it stays off. Where you can have a Government Center, a trigger switches it on
again, so that you can research it there and earn the sight. No trigger may change resource 50, which Writing sets:
that shows you the land of your ally too, also when it is set to 0 (F-0057).
"""

from dataclasses import replace

from ror_missions import changes
from ror_missions.conversion import switched
from ror_missions.goals import you
from ror_missions.names import object_name
from ror_missions.originals import AGES, Original
from scenarios.library import Scenario, new_trigger

NAME = "Writing"
BUILDS = ("Villager", "Town Center")  # With one of them you can put up a Government Center.


def _given_with_the_start(mission: Original) -> bool:
    """See whether the game would give you Writing at the start, and an ally would be seen by it."""
    person = you(mission)
    if AGES.index(person.age) < AGES.index("Iron Age") or NAME in person.switched_off:
        return False
    return any(
        changes.ALLY in (person.stances[other.number - 1], other.stances[person.number - 1])
        for other in mission.players
        if other is not person
    )


def _can_research(mission: Original) -> bool:
    person = you(mission)
    if "Government Center" in person.switched_off:
        return False
    named = {object_name(thing.kind) for thing in (*person.objects, *mission.neutral)}
    return bool(named & {"Government Center", *BUILDS})


def without_writing(mission: Original) -> Original:
    """Return the mission in which you start without Writing, where it matters."""
    if not _given_with_the_start(mission):
        return mission
    number = you(mission).number
    players = tuple(
        replace(player, switched_off=(*player.switched_off, NAME)) if player.number == number else player
        for player in mission.players
    )
    return replace(mission, players=players)


def give_back(scenario: Scenario, mission: Original) -> None:
    """Switch Writing on again for you, where you can research it. `mission` still has your options as they were."""
    if not (_given_with_the_start(mission) and _can_research(mission)):
        return
    person = you(mission).number
    trigger = new_trigger(scenario, "You can research Writing")
    _ = trigger.new_condition.timer(timer=1)
    for technology in switched((NAME,), "technologies"):
        _ = trigger.new_effect.enable_disable_technology(source_player=person, technology=technology, enabled=1)
