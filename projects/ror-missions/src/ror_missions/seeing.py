"""Lets whoever comes over the sea know where the person is, without having met him.

His ships go for what somebody of his has seen. So a trigger gives him a Map Revealer at the water of the person, which
shows that spot to him alone, costs no room, and cannot be attacked. It goes when he has no soldier and no villager
left, so that it never keeps him from being defeated. One of his ships also sails there a minute before his first wave.
"""

from ror_missions.names import object_name
from ror_missions.originals import Original
from ror_missions.our_scripts import Rules
from ror_missions.settings import MINUTE, Settings, all_settings
from ror_missions.shores import WARSHIPS, shore
from scenarios.library import Scenario, new_trigger

REVEALER = 837  # Map Revealer of Return of Rome. It sees 4 tiles.
SETTLED = 2  # Seconds, as for all that a trigger does at the start.
CIVILIAN, MILITARY = 3, 4  # The types of objects in a condition.
PERSON = 1
PEEK = 138  # The goal with the second in which the ship leaves.


def by_sea(settings: Settings) -> bool:
    """Say whether an opponent goes for the person with ships of war."""
    ships = settings.get("attack", {}).get("how") == "ships" or "fleet" in settings
    return ships and settings.get("foe", PERSON) == PERSON


def show(scenario: Scenario, original: Original, mission: str) -> None:
    """Give each opponent who comes over the sea his sight of the water of the person."""
    for player in original.players:
        number = player.number
        # Without a ship or a Dock on the map we do not know his water. Each of ours has one.
        afloat = any(object_name(thing.kind) in WARSHIPS | {"Dock"} for thing in player.objects)
        if not (afloat and by_sea(all_settings().get(mission, {}).get(str(number), {}))):
            continue
        x, y = shore(original, player)
        seen = new_trigger(scenario, f"player {number} knows where your water is")
        _ = seen.new_condition.timer(timer=SETTLED)
        _ = seen.new_effect.create_object(
            object_list_unit_id=REVEALER, source_player=number, location_x=x, location_y=y
        )
        gone = new_trigger(scenario, f"player {number} has nobody left who could go there")
        for kind in (CIVILIAN, MILITARY):
            _ = gone.new_condition.own_fewer_objects(quantity=0, object_type=kind, source_player=number)
        _ = gone.new_effect.remove_object(object_list_unit_id=REVEALER, source_player=number)


def peek(settings: Settings) -> str:
    """Return the part of a script that sends one warship to look, beside its guards. It stands behind the waves."""
    attack = settings.get("attack", {})
    if attack.get("how") != "ships" or not by_sea(settings):
        return ""
    rules = Rules()
    rules.constant("gl-peek", PEEK)
    rules.rule(
        ["true"], ["up-modify-goal gl-peek g:= gl-first", f"up-modify-goal gl-peek c:- {MINUTE}", "disable-self"]
    )
    due = "up-compare-goal gl-time g:>= gl-peek"
    rules.rule([due], ["up-full-reset-search", "up-find-local c: warship-class c: 40"])
    rules.rule(
        [due, f"up-set-target-object search-local c: {settings.get('guards', 0)}"],
        [
            "up-full-reset-search",
            "up-find-local c: warship-class c: 1",
            "up-target-point gl-camp-x action-move -1 -1",
            "disable-self",
        ],
    )
    return "\n".join(rules.lines)
