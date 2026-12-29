"""Sends soldiers by triggers: new ones from the camps of an opponent to his city, or a whole army at the person."""

from dataclasses import dataclass

from ror_missions.changes import reinforcements, storm
from ror_missions.cursor import UnreadableError
from ror_missions.goals import label
from ror_missions.names import object_name
from ror_missions.originals import Original
from ror_missions.settings import rome_id
from scenarios.library import Scenario, Trigger, new_trigger

FIGHTERS = frozenset({"Phalanx", "Bowman", "Catapult"})
MOVE = 1  # The order of an effect.
BESIDE = 3  # Tiles around the place where they appear.


def reinforce(scenario: Scenario, original: Original, numbers: dict[int, int], mission: str) -> None:
    """Write one trigger for each camp that sends soldiers.

    Raises:
        UnreadableError: there is no Town Center at the place of a camp.
    """
    plan = reinforcements(mission)
    player = next((each for each in original.players if plan and each.number == plan["player"]), None)
    if plan is None or player is None:  # A made-up mission of the tests can have fewer players.
        return
    (x, y), (city_x, city_y) = plan["at"], plan["to"]
    for name, place in plan["camps"].items():
        centers = [
            each
            for each in player.objects
            if object_name(each.kind) == "Town Center" and [int(each.x), int(each.y)] == place
        ]
        if not centers:
            raise UnreadableError(f"{player.name} has no Town Center at {place}.")
        sent = new_trigger(scenario, f"from the camps of {label(player)} comes a {name}")
        march = March(at=(x, y), to=(city_x, city_y), every=plan["every"], most=plan["most"])
        send_soldiers(sent, player.number, rome_id(name), numbers[centers[0].id], march)


@dataclass(frozen=True)
class March:
    """Where the new ones appear, where they go, and how often and how many."""

    at: tuple[int, int]
    to: tuple[int, int]
    every: int  # Seconds.
    most: int  # So many of them he has at the most.


def send_soldiers(sent: Trigger, player: int, kind: int, camp: int, march: March) -> None:
    """Make a trigger send one soldier of a camp again and again, while the camp stands."""
    (x, y), (city_x, city_y) = march.at, march.to
    sent.looping = True
    _ = sent.new_condition.timer(timer=march.every)
    _ = sent.new_condition.destroy_object(unit_object=camp, inverted=1)
    _ = sent.new_condition.own_fewer_objects(quantity=march.most - 1, object_list=kind, source_player=player)
    _ = sent.new_effect.create_object(object_list_unit_id=kind, source_player=player, location_x=x, location_y=y)
    _ = sent.new_effect.task_object(
        object_list_unit_id=kind,
        source_player=player,
        area_x1=x - BESIDE,
        area_y1=y - BESIDE,
        area_x2=x + BESIDE,
        area_y2=y + BESIDE,
        location_x=city_x,
        location_y=city_y,
        action_type=MOVE,
    )


def send_all(scenario: Scenario, original: Original, mission: str) -> None:
    """Send the whole army of an opponent at once: over the fields first, and then into the city until all have fallen.

    His script alone was seen to leave them idle, and its group holds 40 men at the most. An order that comes again
    also moves those who lost their way or have nobody left to fight. It goes to all of his of a kind, wherever they
    are, and not to chosen men, so that none gets it whom a Priest has converted.
    """
    plan = storm(mission)
    player = next((each for each in original.players if plan and each.number == plan["player"]), None)
    if plan is None or player is None:
        return
    kinds = sorted({rome_id(name) for each in player.objects if (name := object_name(each.kind)) in FIGHTERS})
    fields = new_trigger(scenario, f"{label(player)} storms the fields")
    later = new_trigger(scenario, f"{label(player)} storms the city from now on")
    city = new_trigger(scenario, f"{label(player)} storms the city")
    city.enabled, city.looping = False, True
    _ = fields.new_condition.timer(timer=plan["first"])
    _ = later.new_condition.timer(timer=plan["then"])
    _ = later.new_effect.activate_trigger(trigger_id=city.trigger_id)
    _ = city.new_condition.timer(timer=plan["every"])
    for trigger, (x, y) in ((fields, plan["fields"]), (city, plan["city"])):
        for kind in kinds:
            _ = trigger.new_effect.attack_move(
                object_list_unit_id=kind,
                source_player=player.number,
                area_x1=0,
                area_y1=0,
                area_x2=original.width - 1,
                area_y2=original.height - 1,
                location_x=x,
                location_y=y,
            )
