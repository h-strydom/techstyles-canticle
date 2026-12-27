"""Writes the triggers that give the soldiers of a player who is to stay at his places their stance."""

from collections.abc import Iterable

from ror_missions.changes import guards, held_back, still
from ror_missions.goals import label
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from scenarios.library import Scenario, new_trigger

DEFENSIVE, STAND_GROUND = 1, 2


def stand(scenario: Scenario, original: Original, numbers: dict[int, int], mission: str) -> None:
    """Give the soldiers of a player who is to stay at his places their stance.

    One who stands still hits only whoever comes within reach. A guard also goes a little way, and comes back.
    """

    def order(player: Player, things: Iterable[Object], stance: int, says: str) -> None:
        trigger = new_trigger(scenario, f"{label(player)} {says}")
        _ = trigger.new_condition.timer(timer=1)
        _ = trigger.new_effect.change_object_stance(
            source_player=player.number,
            selected_object_ids=[numbers[thing.id] for thing in things],
            attack_stance=stance,
        )

    for player in original.players:
        if player.number in still(mission):
            order(player, player.objects, STAND_GROUND, "stands still")
        if player.number in guards(mission):
            order(player, player.objects, DEFENSIVE, "stands guard")
        for name in held_back(mission, player.number):
            things = [thing for thing in player.objects if object_name(thing.kind) == name]
            order(player, things, STAND_GROUND, f"holds back a {name}")
