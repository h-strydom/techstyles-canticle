"""Sees to it that an opponent can pay for his Wonder at his minute, by triggers.

His villagers gather for it (scripts/general/wonder.per). That was not in time: on Hard the Persians of Alexander the
Great began 9 minutes late, and Lydia's Wonder had long fallen (version 716). By the numbers it cannot be: a fifth of
his villagers cut wood, too few for 1000 by then. So at his minute a trigger fills each of the three stocks that is
short, once, and not when he has begun it. That is a gift, and the rules say so. Only the settings with "paid" have it.
"""

from collections.abc import Callable

from ror_missions.settings import Town, numbers
from ror_missions.sources import ON_LEVEL, ask_level
from scenarios.library import Scenario, Trigger, new_trigger

PAID = 1200  # Of each. A Wonder takes 1000 (tree.json), and a Farm or a Storage Pit may be ordered in the same second.
RESOURCES = {"wood": 1, "stone": 2, "gold": 3}
MOMENT = 2  # Seconds for which the stocks are looked at, so that nothing is filled after he has paid.
NOT_YET, DONE = 0, 1
EQUAL, SET = 0, 1
_CHANGE_VARIABLE = 56  # The effect in a trigger.


def _unused(scenario: Scenario) -> int:
    used = [
        effect.variable
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.effect_type == _CHANGE_VARIABLE
    ]
    return max(used, default=-1) + 1


def _fills(scenario: Scenario, number: int, name: str) -> tuple[list[Trigger], Trigger]:
    """Return the triggers that fill what is short, and the one that ends their moment. All are off."""
    found = list[Trigger]()
    for what, resource in RESOURCES.items():
        fill = new_trigger(scenario, f"{name}, {what}")
        fill.enabled = False
        _ = fill.new_condition.accumulate_attribute(quantity=PAID, attribute=resource, source_player=number, inverted=1)
        _ = fill.new_effect.modify_resource(quantity=PAID, tribute_list=resource, source_player=number, operation=SET)
        found.append(fill)
    over = new_trigger(scenario, f"{name}, the moment is over")
    over.enabled = False
    _ = over.new_condition.timer(timer=MOMENT)
    for fill in found:
        _ = over.new_effect.deactivate_trigger(trigger_id=fill.trigger_id)
    return found, over


def keep_minute(
    scenario: Scenario,
    player: tuple[int, str],
    town: Town,
    fallen: list[Trigger],
    begun: Callable[[Trigger], None],
) -> None:
    """Fill his stocks at his minute, or the wait after `fallen` fire. `player` is his number and label.

    `fallen` hear that the Wonder before his is gone, and `begun` is the condition that hears that his own is begun.
    """
    if not town.get("wonder", {}).get("paid"):
        return
    number, label = player
    name = f"{label}: the price of his Wonder"
    variable = _unused(scenario)
    started = new_trigger(scenario, f"{name}, he has begun it")
    begun(started)
    _ = started.new_effect.change_variable(quantity=DONE, operation=SET, variable=variable)
    dues = list[tuple[Trigger, bool]]()  # With True it waits for one of `fallen`.
    for level, asks in ON_LEVEL.items():
        found = numbers(level, {"town": town})
        times = [("latest", "at his latest", False), ("wait", "after the one before", True)]
        for place, asked in enumerate(asks):
            for key, when, waits in times:
                if (seconds := found.get(f"gl-wonder-{key}")) is None:  # Nobody's Wonder moves his.
                    continue
                due = new_trigger(scenario, f"{name}, {level} {place}, {when}")
                due.enabled = not waits
                ask_level(due, asked)
                _ = due.new_condition.timer(timer=seconds)
                _ = due.new_condition.variable_value(quantity=NOT_YET, variable=variable, comparison=EQUAL)
                _ = due.new_effect.change_variable(quantity=DONE, operation=SET, variable=variable)
                dues.append((due, waits))
    fills, over = _fills(scenario, number, name)
    for due, waits in dues:
        for one in fallen if waits else []:
            _ = one.new_effect.activate_trigger(trigger_id=due.trigger_id)
        for each in (*fills, over):
            _ = due.new_effect.activate_trigger(trigger_id=each.trigger_id)
    for fill in fills:
        _ = started.new_effect.deactivate_trigger(trigger_id=fill.trigger_id)
