"""Lets whoever comes over the sea know where the person is, without having met him.

His ships go for what somebody of his has seen. So a trigger gives him a Map Revealer where his waves of ships go, or
at the water of the person, which shows that spot to him alone, costs no room, and cannot be attacked. It goes when he
has no soldier, no villager and no Dock left, so that it never keeps him from being defeated. One of his ships also
sails there a minute before his first wave, when neither the guards nor that wave need it.
"""

from ror_missions.conversion import switched
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.our_scripts import Rules
from ror_missions.settings import MINUTE, Settings, all_settings
from ror_missions.shores import WARSHIPS, shore
from ror_missions.waves import leader
from scenarios.library import Scenario, new_trigger

REVEALER = 837  # Map Revealer of Return of Rome. It sees 4 tiles.
SETTLED = 2  # Seconds, as for all that a trigger does at the start.
CIVILIAN, MILITARY = 3, 4  # The types of objects in a condition.
PRIEST_GROUP = 18  # The class of a Priest, who may be neither to a condition.
PERSON = 1
PEEK = 138  # The goal with the second in which the ship leaves.


def by_sea(settings: Settings) -> bool:
    """Say whether an opponent goes for the person with ships of war."""
    ships = settings.get("attack", {}).get("how") == "ships" or "fleet" in settings
    return ships and settings.get("foe", PERSON) == PERSON


def _spots(original: Original, mission: str, player: Player, settings: Settings) -> list[tuple[int, int]]:
    """Give where his waves of ships go, or else your water, and a second place when the settings name one."""
    attack = settings.get("attack", {})
    first = leader(original, player, mission).goal if attack.get("how") == "ships" else shore(original, player)
    return [first, *([(more[0], more[1])] if (more := attack.get("sees")) else [])]


def _gone(scenario: Scenario, number: int) -> None:
    """Take his sight when he has nobody, and no Dock that could give him a ship again."""
    gone = new_trigger(scenario, f"player {number} has nobody left who could go there")
    for kind in (CIVILIAN, MILITARY):
        _ = gone.new_condition.own_fewer_objects(quantity=0, object_type=kind, source_player=number)
    for dock in switched(("Dock",), "buildings"):
        _ = gone.new_condition.own_fewer_objects(quantity=0, object_list=dock, source_player=number)
    _ = gone.new_effect.remove_object(object_list_unit_id=REVEALER, source_player=number)


def show(scenario: Scenario, original: Original, mission: str) -> None:
    """Give each opponent who comes over the sea his sight of the person."""
    for player in original.players:
        number = player.number
        settings = all_settings().get(mission, {}).get(str(number), {})
        # Without a ship or a Dock on the map we do not know his water. Each of ours has one, or builds its harbour and
        # sends its waves where his sheet names.
        afloat = any(object_name(thing.kind) in WARSHIPS | {"Dock"} for thing in player.objects)
        builds = settings.get("town", {}).get("builds", {})
        harbour = "Dock" in builds and settings.get("attack", {}).get("how") == "ships"
        # He builds it beside his town. Who has no town either has no water, and is given no sight.
        afloat = afloat or (harbour and any(object_name(thing.kind) == "Town Center" for thing in player.objects))
        if not (afloat and by_sea(settings)):
            continue
        seen = new_trigger(scenario, f"player {number} knows where you are")
        _ = seen.new_condition.timer(timer=SETTLED)
        for x, y in _spots(original, mission, player, settings):
            _ = seen.new_effect.create_object(
                object_list_unit_id=REVEALER, source_player=number, location_x=x, location_y=y
            )
        _gone(scenario, number)


def peek(settings: Settings) -> str:
    """Return the part of a script that sends one warship to look. It stands behind the waves.

    Only one that neither the guards nor the first wave need, so a ship that he cannot replace makes no wave late.
    """
    attack = settings.get("attack", {})
    if attack.get("how") != "ships" or not by_sea(settings):
        return ""
    rules = Rules()
    rules.constant("gl-peek", PEEK)
    rules.rule(
        ["true"], ["up-modify-goal gl-peek g:= gl-first", f"up-modify-goal gl-peek c:- {MINUTE}", "disable-self"]
    )
    due = ["up-compare-goal gl-time g:>= gl-peek", "up-compare-goal gl-time g:< gl-first"]
    rules.rule(
        due,
        [
            "up-full-reset-search",
            "up-find-local c: warship-class c: 40",
            "up-get-search-state gl-found",
            f"up-modify-goal gl-found c:- {settings.get('guards', 0)}",
        ],
    )
    rules.rule(
        [*due, "up-compare-goal gl-found g:> gl-wave-size"],
        [
            "up-full-reset-search",
            "up-find-local c: warship-class c: 1",
            "up-target-point gl-camp-x action-move -1 -1",
            "disable-self",
        ],
    )
    return "\n".join(rules.lines)
