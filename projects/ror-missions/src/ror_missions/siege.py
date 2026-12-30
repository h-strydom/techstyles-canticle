"""Siege weapons for a wall: whoever may have them in his mission gets them once his men have seen one (#4335).

The user, 2026-12-30: "if it's a mission they can get siege they should get siege". Without a wall nothing changes:
the Siege Workshop is built and Stone Throwers are trained only after a wave has seen wall pieces (breach.per). An
approved mission keeps its waves: who could have had them there is listed in approved.json.
"""

from ror_missions.boat_wood import until_the_transport, wood_of_the_landings
from ror_missions.bowmen import can_train
from ror_missions.names import object_name
from ror_missions.originals import Player
from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings, rome_id

THROWERS = 2  # So many he keeps, and takes along in a wave.
SIEGE = frozenset({"Stone Thrower", "Catapult", "Heavy Catapult", "Ballista", "Helepolis"})
MAKERS = ("Archery Range", "Siege Workshop")  # The second needs the first.
WALLED = "goal gl-breach-walled 1"


def wants_siege(settings: Settings, player: Player) -> bool:
    """Say whether he could have siege weapons and his settings give him none."""
    attack = settings.get("attack", {})
    town = settings.get("town")
    if not town or town.get("weak") or not attack or attack.get("how") or "follows" in attack or "calls" in settings:
        return False
    gathers_gold = bool((*town.get("gather", []), 0, 0, 0)[2])
    steps = settings.get("army", [])
    trained = set(settings.get("trains", {})) | {kind for step in steps for kind in step.get("trains", {})}
    standing = {object_name(thing.kind) for thing in player.objects}
    if not gathers_gold or (trained | standing) & SIEGE or any(step.get("siege") for step in steps):
        return False
    with_makers = settings.copy()
    with_makers["town"] = {**town, "builds": {**town.get("builds", {}), **dict.fromkeys(MAKERS, 1)}}
    return can_train(with_makers, player, "Stone Thrower")


def before_the_pick(rules: Rules, settings: Settings) -> None:
    """Say how many throwers the wave that may leave now takes. On Hard they come on top of it, so that it is no
    weaker. Below Hard they take places, at most one for each three men.
    """
    if not settings.get("attack", {}).get("wall_siege"):
        return
    for name, number in {"gl-throwers": 479, "gl-siege-top": 480}.items():
        rules.constant(name, number)
    rules.rule(["true"], ["set-goal gl-throwers 0", "disable-self"])
    rules.rule(["true"], ["set-goal gl-siege 0", "set-goal gl-siege-top 0"])
    rules.rule(["difficulty <= 1"], ["up-modify-goal gl-siege-top g:= gl-throwers"])
    for throwers in range(1, THROWERS + 1):
        size = f"up-compare-goal gl-wave-size >= {4 * throwers}"
        below = ["difficulty >= 2", "up-compare-goal gl-throwers > 0", size]
        rules.rule(below, [f"set-goal gl-siege {throwers}"])


def on_top(settings: Settings, stays: list[str]) -> list[str]:
    """Find the throwers that come on top of a wave, behind the cut to its size."""
    if not settings.get("attack", {}).get("wall_siege"):
        return []
    return ["up-find-local c: siege-weapon-class g: gl-siege-top", *stays]


def siege_rules(settings: Settings) -> str:
    """Return the rules that get him his siege weapons. They stand behind the general script.

    They wait for saved food and the wood of a first transport, as all his other spending does.
    """
    if not settings.get("attack", {}).get("wall_siege"):
        return ""
    holding = "or (goal gl-holding 0) (town-under-attack)"
    waits = list(dict.fromkeys([holding, *wood_of_the_landings(settings), *until_the_transport(settings)]))
    rules = Rules()
    for name in MAKERS:
        building = rome_id(name)
        facts = [WALLED, f"building-type-count-total {building} < 1", *waits, f"can-build {building}"]
        rules.rule(facts, [f"build {building}"])
    thrower = rome_id("Stone Thrower")
    facts = [WALLED, f"unit-type-count-total {thrower} < {THROWERS}", *waits, f"can-train {thrower}"]
    rules.rule(facts, [f"train {thrower}"])
    rules.rule([WALLED], [f"set-goal gl-throwers {THROWERS}"])
    return "\n".join(rules.lines).strip("\n")
