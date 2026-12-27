"""Sends new soldiers from the camps of an opponent to his city, by triggers, as long as each camp stands."""

from ror_missions.changes import reinforcements
from ror_missions.cursor import UnreadableError
from ror_missions.goals import label
from ror_missions.names import object_name
from ror_missions.originals import Original
from ror_missions.settings import rome_id
from scenarios.library import Scenario, new_trigger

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
        kind = rome_id(name)
        sent = new_trigger(scenario, f"from the camps of {label(player)} comes a {name}")
        sent.looping = True
        _ = sent.new_condition.timer(timer=plan["every"])
        _ = sent.new_condition.destroy_object(unit_object=numbers[centers[0].id], inverted=1)
        _ = sent.new_condition.own_fewer_objects(
            quantity=plan["most"] - 1, object_list=kind, source_player=player.number
        )
        _ = sent.new_effect.create_object(
            object_list_unit_id=kind, source_player=player.number, location_x=x, location_y=y
        )
        _ = sent.new_effect.task_object(
            object_list_unit_id=kind,
            source_player=player.number,
            area_x1=x - BESIDE,
            area_y1=y - BESIDE,
            area_x2=x + BESIDE,
            area_y2=y + BESIDE,
            location_x=city_x,
            location_y=city_y,
            action_type=MOVE,
        )
