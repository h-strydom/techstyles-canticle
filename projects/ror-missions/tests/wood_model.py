"""When the wood for a first transport is there, by arithmetic. The army model leaves wood out.

It charges first all that his script buys without waiting for the transport: what he builds, the farms, the Houses for
his people and the units that cost wood. A villager's wood a minute is our assumption, and nobody has measured it.
"""

import math

from campaign import rules_of

from ror_missions import settings
from ror_missions.camps import BUILDINGS
from ror_missions.cursor import UnreadableError
from ror_missions.limits import later_forms, price
from ror_missions.names import object_name
from ror_missions.originals import Player
from ror_missions.settings import numbers, rome_id

WOOD_A_MINUTE = 18  # 20, and 90% of it, because his sources last longer.
VILLAGER_SECONDS = 25
TRANSPORT_SECONDS = 40  # So long the Dock takes for it.
HOUSE, FARM, FARM_ID = 30, 75, 50
# What the town part builds without being told, when he has none.
ALWAYS = ("Storage Pit", "Granary")


def _waits(text: str, action: str) -> bool:
    """Say whether every rule with this action waits for the transport or for wood to spare."""
    found = [rule for rule in rules_of(text) if action in rule.partition("=>")[2]]
    return bool(found) and all("(wood-amount >= " in rule.partition("=>")[0] for rule in found)


def _wood(name: str) -> int:
    return price(rome_id(name))[1]


def spent_first(player: Player, his: settings.Settings, level: str, text: str) -> int:
    """Give the wood that goes elsewhere before his transport."""
    values, town = numbers(level, his), his.get("town", {})
    standing = [object_name(thing.kind) for thing in player.objects]
    builds = {**dict.fromkeys(ALWAYS, 1), **town.get("builds", {})}
    spent = sum(
        (wanted - standing.count(name)) * _wood(name)
        for name, wanted in builds.items()
        if wanted > standing.count(name) and not _waits(text, f"(build {rome_id(name)})")
    )
    if not _waits(text, "(build farm-first)"):
        spent += max(0, values["gl-farms-wanted"] - standing.count("Farm")) * FARM
    for place, name in enumerate(his.get("trains", {}), start=1):
        if name == "Light Transport" or not _wood(name) or _waits(text, f"(train {rome_id(name)})"):
            continue
        line = {rome_id(name), *later_forms(rome_id(name))}
        there = sum(1 for each in standing if each and _id(each) in line)
        spent += max(0, values[f"gl-wanted-{place}"] - there) * _wood(name)
    return spent + _houses(values["gl-villagers-wanted"], standing) * HOUSE


def _id(name: str) -> int:
    try:
        return rome_id(name)
    except UnreadableError:  # A thing that Return of Rome does not have.
        return -1


def _scenery(name: str) -> bool:
    """Say whether a thing takes no room: a wall, a tower or a flag."""
    return name in {"Flag", "Flare"} or name.endswith(("Wall", "Tower"))


def _houses(villagers: int, standing: list[str]) -> int:
    """Count the Houses that his people need when all villagers that he wants are there."""
    units = sum(1 for each in standing if each and each not in BUILDINGS and not _scenery(each))
    units += max(0, villagers - standing.count("Villager"))
    room = 4 * (standing.count("House") + standing.count("Town Center"))
    return max(0, math.ceil((units - room) / 4))


def transport_ready(player: Player, his: settings.Settings, level: str, text: str) -> int:
    """Give the second in which his first transport is there."""
    values, gather = numbers(level, his), his.get("town", {}).get("gather", [0, 0])
    villagers = float(sum(object_name(thing.kind) == "Villager" for thing in player.objects))
    wood, needed = (
        float(player.wood + his.get("wood", 0)),
        price(rome_id("Light Transport"))[1] + spent_first(player, his, level, text),
    )
    second = 0
    while wood < needed:
        second += 1
        villagers = min(values["gl-villagers-wanted"], villagers + 1 / VILLAGER_SECONDS)
        wood += villagers * gather[1] / 100 * WOOD_A_MINUTE / 60
    return second + TRANSPORT_SECONDS
