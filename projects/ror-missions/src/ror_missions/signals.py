"""What the script of an opponent waits for, and the triggers that tell it.

A script cannot see who is defeated, what the person owns, or whose Wonder fell, so a trigger sends a number. The
number reaches every computer player, so it holds the one for whom it is meant.
"""

from ror_missions.allowed import WONDER
from ror_missions.conversion import switched
from ror_missions.goals import label, you
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.our_scripts import script
from ror_missions.settings import Settings, all_settings
from scenarios.library import Scenario, Trigger, new_trigger

TOWN, WONDER_FALLEN, FALLEN = 10, 20, 30  # The number of the player is added.
CENTER = 109  # The one that stands from the start. Villagers build the others.
VILLAGERS = 4  # The class of all villagers. Their id changes with their work.


def signal(kind: int, number: int) -> int:
    return kind + number


def wonder(number: int) -> str:
    """Return the part of a script that builds a Wonder when the one before it has fallen."""
    return script("general/wonder").replace("wonder-signal", str(signal(WONDER_FALLEN, number)))


def _send(trigger: Trigger, number: int) -> None:
    _ = trigger.new_effect.ai_script_goal(ai_script_goal=number)


def _centers() -> tuple[int, ...]:
    return (CENTER, *switched(("Town Center",), "buildings"))


def _town(scenario: Scenario, person: int, number: int) -> None:
    for form in _centers():
        seen = new_trigger(scenario, f"player {number} hears that you have a Town Center ({form})")
        _ = seen.new_condition.own_objects(quantity=1, object_list=form, source_player=person)
        _send(seen, signal(TOWN, number))


def _beaten_foe(scenario: Scenario, foe: int, number: int, name: str) -> None:
    """Tell a player that a foe is defeated, or has no villager and no Town Center left, so that he turns."""
    fallen = new_trigger(scenario, f"{name} hears that player {foe} is defeated")
    _ = fallen.new_condition.player_defeated(source_player=foe)
    _send(fallen, signal(FALLEN, number))
    lost = new_trigger(scenario, f"{name} hears that player {foe} has no villager and no Town Center")
    _ = lost.new_condition.own_fewer_objects(quantity=0, object_group=VILLAGERS, source_player=foe)
    for form in _centers():
        _ = lost.new_condition.own_fewer_objects(quantity=0, object_list=form, source_player=foe)
    _send(lost, signal(FALLEN, number))


def _wonder(scenario: Scenario, original: Original, before: int, player: Player, earlier: int | None) -> None:
    """Tell a player that the Wonder of another has fallen, or that the other is defeated before he had one."""
    (form,) = switched((WONDER,), "buildings")
    number, name = player.number, label(player)
    stands = any(object_name(thing.kind) == WONDER for thing in original.players[before - 1].objects)
    gone = new_trigger(scenario, f"{name} hears that the Wonder of player {before} has fallen")
    _ = gone.new_condition.own_fewer_objects(quantity=0, object_list=form, source_player=before)
    _send(gone, signal(WONDER_FALLEN, number))
    if stands:
        return
    gone.enabled = False  # At first he has none, and that is no fall.
    begun = new_trigger(scenario, f"player {before} has begun a Wonder")
    _ = begun.new_condition.own_objects(quantity=1, object_list=form, source_player=before)
    _ = begun.new_effect.activate_trigger(trigger_id=gone.trigger_id)
    beaten = new_trigger(scenario, f"{name} hears that player {before} is defeated")
    _ = beaten.new_condition.player_defeated(source_player=before)
    if earlier is not None:  # Nobody is next as long as the Wonder that he waited for stands.
        _ = beaten.new_condition.own_fewer_objects(quantity=0, object_list=form, source_player=earlier)
    _send(beaten, signal(WONDER_FALLEN, number))


def tell(scenario: Scenario, original: Original, mission: str) -> None:
    """Write the triggers for everything that a script of this mission waits for."""
    mine: dict[str, Settings] = all_settings().get(mission, {})
    for player in original.players:
        his = mine.get(str(player.number), {})
        attack = his.get("attack", {})
        if attack.get("after") == "town":
            _town(scenario, you(original).number, player.number)
        foes = attack.get("foes", [])
        if len(foes) > 1:
            _beaten_foe(scenario, foes[0][0], player.number, label(player))
        if plan := his.get("town", {}).get("wonder"):
            before = int(plan["after"])
            waited = mine.get(str(before), {}).get("town", {}).get("wonder")
            earlier = int(waited["after"]) if waited else None
            _wonder(scenario, original, before, player, earlier)
