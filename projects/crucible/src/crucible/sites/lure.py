"""Sends a few soldiers of a computer player to a site that its side does not hold. Off until a match decides.

Computer players may not go to a site by themselves. This needs no file of theirs: from the Feudal Age on, now and
then, a few of the soldiers that stand at home walk there, and only while twice as many and more stay.
"""

from AoE2ScenarioParser.datasets.techs import TechInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import Comparison, ObjectType  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.field import YOU, Field, Kind
from crucible.sites.script import FIRST_VARIABLE
from scenarios.library import Scenario, new_trigger

PARTY, KEPT = 4, 8  # soldiers that are sent, and that stay at home at least
EVERY = (
    240  # seconds between two parties, and a little more for each further site so that they do not all leave at once
)
APART = 37
HOME = 20  # tiles from the Town Center within which a soldier is at home


def _home(field: Field, player: int) -> dict[str, int]:
    start = field.start(player)
    x, y, last = int(start.x), int(start.y), field.size - 1
    return {
        "area_x1": max(0, x - HOME),
        "area_y1": max(0, y - HOME),
        "area_x2": min(last, x + HOME),
        "area_y2": min(last, y + HOME),
    }


def add(scenario: Scenario, field: Field) -> None:
    """Add the triggers for all players but the first, who is the human."""
    sites = [thing for thing in field.things if thing.kind is Kind.SITE]
    teams = field.teams or field.players()
    for number, site in enumerate(sites):
        for player in field.players():
            if player == YOU:
                continue
            trigger = new_trigger(scenario, f"Crucible: player {player} goes to site {number}")
            trigger.looping = True
            _ = trigger.new_condition.timer(timer=EVERY + APART * number)
            _ = trigger.new_condition.research_technology(source_player=player, technology=TechInfo.FEUDAL_AGE.ID)
            _ = trigger.new_condition.objects_in_area(
                quantity=PARTY + KEPT, source_player=player, object_type=ObjectType.MILITARY, **_home(field, player)
            )
            for friend, team in enumerate(teams, start=YOU):
                if team == teams[player - YOU]:
                    _ = trigger.new_condition.variable_value(
                        variable=FIRST_VARIABLE + number, quantity=friend, comparison=Comparison.EQUAL, inverted=1
                    )
            _ = trigger.new_effect.attack_move(
                source_player=player,
                object_type=ObjectType.MILITARY,
                location_x=int(site.x),
                location_y=int(site.y),
                max_units_affected=PARTY,
                **_home(field, player),
            )
