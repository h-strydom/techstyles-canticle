"""Siege weapons for a wall: whoever may have them in his mission gets them once his men have seen one (#4335).

The user, 2026-12-30: "if it's a mission they can get siege they should get siege". Without a wall nothing changes:
the Siege Workshop is built and Stone Throwers are trained only after a wave has seen wall pieces (breach.per). They
take places of a wave, which stays as large. An approved mission keeps its waves: who could have had them there is
listed in approved.json.
"""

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


def siege_rules() -> str:
    """Return the rules that get him his siege weapons. They stand behind the general script."""
    rules = Rules()
    for name in MAKERS:
        building = rome_id(name)
        facts = [WALLED, f"building-type-count-total {building} < 1", f"can-build {building}"]
        rules.rule(facts, [f"build {building}"])
    thrower = rome_id("Stone Thrower")
    facts = [WALLED, f"unit-type-count-total {thrower} < {THROWERS}", f"can-train {thrower}"]
    rules.rule(facts, [f"train {thrower}"])
    rules.rule([WALLED], [f"set-goal gl-siege {THROWERS}"])
    return "\n".join(rules.lines).strip("\n")
