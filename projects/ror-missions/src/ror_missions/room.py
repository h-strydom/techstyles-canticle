"""Gives room for more people to an opponent who trains and starts without it.

4 for each House and each Town Center, and some start with more people than that. Nineveh had 111 and room for 108,
so its only villager built its Wonder and no second one could be trained to build a House. Whoever has no town cannot
build one at all. A trigger adds the room, so that nothing on the map changes.

A town marked `crowded` finds no land for its Houses (F-0049): its villagers and soldiers stopped where the room ended,
although it was rich. It gets room for all that it wants.
"""

from ror_missions import changes
from ror_missions.army_defaults import with_army
from ror_missions.camps import BUILDINGS, CAPTURED, SCENERY, WALLS
from ror_missions.conversion import left_out
from ror_missions.economy import settle
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.production import extra
from ror_missions.settings import SHARES, Settings, all_settings, numbers
from scenarios.library import Scenario, new_trigger

ROOM = 4  # The resource of a trigger: room for people.
ADD = 2  # The operation of a trigger.
A_BUILDING = 4  # People that a House or a Town Center holds, seen in Return of Rome on 2026-12-27.
LIMIT = 200  # The population limit of every player, which room beyond does not lift.
SPARE = 8  # For whoever has a town: enough for some villagers, who then build Houses.


def make_room(scenario: Scenario, original: Original, mission: str) -> None:
    """Write a trigger for everybody who lacks room: one with a town for his villagers, another for all he trains."""
    if not (theirs := all_settings().get(mission)):
        return
    present = changes.on_top_of(original, mission)
    for number, his in theirs.items():
        if int(number) > len(present.players):  # A mission made up for a test may hold fewer.
            continue
        if not (his.get("trains") or his.get("town", {}).get("villagers")):
            continue
        player = present.players[int(number) - 1]
        names = [object_name(thing.kind) for thing in player.objects if not left_out(thing.kind)]
        people = sum(name not in BUILDINGS | WALLS | SCENERY | CAPTURED for name in names)
        room = A_BUILDING * sum(name in ("House", "Town Center") for name in names)
        has_town = "town" in his
        need = people + (SPARE if has_town else max(SPARE, _all_wanted(his, player)))
        if his.get("town", {}).get("crowded"):
            need = min(LIMIT, people + _everybody(his, player))
        elif has_town and room > people:
            continue
        if room >= need:
            continue
        trigger = new_trigger(scenario, f"{player.name} ({number}) has room for more people")
        _ = trigger.new_condition.timer(timer=1)
        _ = trigger.new_effect.modify_resource(
            quantity=need - room, tribute_list=ROOM, source_player=int(number), operation=ADD
        )


def _everybody(his: Settings, player: Player) -> int:
    """Count the villagers, soldiers and ships that a town can ever want, on the level that wants most.

    His script wants more villagers where his attacks ask for them (economy.py), so the settled settings count. A rich
    town of Hard trains beyond its numbers with each building that it adds (production.py), so those count too.
    """
    ready = with_army(settle(player, his), player)
    villagers = max(numbers(level, ready)["gl-villagers-wanted"] for level in SHARES)
    steps = sum(sum(step.get("trains", {}).values()) for step in ready.get("army", []))
    soldiers = max(
        sum(v for name, v in numbers(level, ready).items() if name.startswith("gl-wanted-")) for level in SHARES
    )
    return villagers + soldiers + steps + extra(ready)


def _all_wanted(his: Settings, player: Player) -> int:
    """Count all that he can ever want to have beside what stands, on Hard."""
    ready = with_army(his, player)
    wanted = sum(value for name, value in numbers("hard", ready).items() if name.startswith("gl-wanted-"))
    return wanted + sum(sum(step.get("trains", {}).values()) for step in ready.get("army", []))
