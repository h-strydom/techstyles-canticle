"""What the script of an opponent waits for, and the triggers that tell it.

A script cannot see what the person owns, or whose Wonder fell, so a trigger sends a number. The
number reaches every computer player, so it holds the one for whom it is meant.
"""

from ror_missions.allowed import WONDER
from ror_missions.changes import ALLY
from ror_missions.conversion import switched
from ror_missions.goals import label, you
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.our_scripts import script
from ror_missions.settings import Settings, all_settings
from scenarios.library import Scenario, Trigger, new_trigger

TOWN, WONDER_FALLEN, WAR, MOVED = 10, 20, 30, 40  # The number of the player is added.
STEPS = 100  # Ten for each step of an army that grows, and the number of the player.
TRICKLE = 200  # Ten for each level on which a script runs, and the number of the player.
BESIDE = 8  # Tiles around a place.
SETTLED = 2  # Seconds. So late the stances of the start are set for sure.
ADD = 2
CENTER = 109  # The one that stands from the start. Villagers build the others.


def signal(kind: int, number: int) -> int:
    return kind + number


def step_signal(step: int, number: int) -> int:
    return STEPS + 10 * step + number


def trickle_signal(level: int, number: int) -> int:
    """Give what a script sends to say on which level it runs, so that triggers give what that level gets."""
    return TRICKLE + 10 * level + number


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


def _war(scenario: Scenario, person: int, number: int) -> None:
    """Tell a player that the person has him no longer as an ally."""
    war = new_trigger(scenario, f"player {number} hears that you are at war")
    _ = war.new_condition.timer(timer=SETTLED)
    _ = war.new_condition.diplomacy_state(quantity=ALLY, inverted=1, source_player=person, target_player=number)
    _send(war, signal(WAR, number))


def _food(scenario: Scenario, number: int, amount: int) -> None:
    gift = new_trigger(scenario, f"player {number} has food for his first villagers")
    _ = gift.new_condition.timer(timer=SETTLED)
    _ = gift.new_effect.modify_resource(quantity=amount, tribute_list=0, source_player=number, operation=ADD)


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


def _moved(scenario: Scenario, person: int, number: int, place: list[int]) -> None:
    """Tell a player that the person has a Town Center at a place."""
    x, y = place
    for form in _centers():
        there = new_trigger(scenario, f"player {number} hears that you have moved ({form})")
        _ = there.new_condition.objects_in_area(
            quantity=1,
            source_player=person,
            object_list=form,
            area_x1=x - BESIDE,
            area_y1=y - BESIDE,
            area_x2=x + BESIDE,
            area_y2=y + BESIDE,
        )
        _send(there, signal(MOVED, number))


def tell(scenario: Scenario, original: Original, mission: str) -> None:
    """Write the triggers for everything that a script of this mission waits for."""
    mine: dict[str, Settings] = all_settings().get(mission, {})
    for player in original.players:
        his = mine.get(str(player.number), {})
        attack = his.get("attack", {})
        if attack.get("after") == "town":
            _town(scenario, you(original).number, player.number)
        if attack.get("after") == "war" or "war_latest" in attack:
            _war(scenario, you(original).number, player.number)
        if place := his.get("landing", {}).get("moved"):
            _moved(scenario, you(original).number, player.number, place)
        if food := his.get("town", {}).get("food"):
            _food(scenario, player.number, food)
        if plan := his.get("town", {}).get("wonder"):
            before = int(plan["after"])
            waited = mine.get(str(before), {}).get("town", {}).get("wonder")
            earlier = int(waited["after"]) if waited else None
            _wonder(scenario, original, before, player, earlier)
