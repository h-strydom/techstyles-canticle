"""Gives resources to an opponent who attacks and has no town, so that he can replace what he loses.

The owner, 2026-12-27: "we should give them a small trickle of resources, the resources should be tied to their
buildings" (rules/README.md, "Resources from buildings"). Every building that stands at the start brings the same share,
walls and gates not. With all of them he gets, in the pause between two waves of a level, the price of one wave of
middle size. So it is more on a higher level, where waves are larger and come sooner. Triggers give it, and only while
he has less of a resource than about one wave costs. A stock without that limit would pay for wave after wave, and a
lost building would change nothing.
"""

import math
from dataclasses import dataclass

from ror_missions.camps import BUILDINGS
from ror_missions.cursor import UnreadableError
from ror_missions.goals import label
from ror_missions.limits import later_forms, price
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.settings import MINUTE, SHARES, Settings, all_settings, numbers, rome_id
from ror_missions.sources import ON_LEVEL, ask_level
from scenarios.library import Scenario, new_trigger

ADD = 2  # The operation of a trigger.
RESOURCES = range(4)  # Food, wood, stone and gold have these numbers.
SHIPS = frozenset({"Scout Ship", "War Galley", "Trireme", "Fire Galley", "Catapult Trireme"})
NO_WARSHIPS = frozenset({"Light Transport", "Heavy Transport", "Fishing Boat"})
CIVILIAN, FEW = 3, 4  # A town that gets them does so only while it has no more civilians than these.
SELDOM, OFTEN = 120, 30  # Seconds between two gifts, at most and at least. A trigger counts whole numbers, so one
SHARE = 4  # building brings about so many units at a time, where that fits between the two.


def gets_resources(settings: Settings) -> bool:
    """Say whether an opponent gets them: he attacks by himself, trains, and has no town that gathers.

    Whoever `follows` a thing leaves only when the person takes it. A town gets them beside what it gathers only when
    its sheet says so, and only while it has few villagers left.
    """
    attack = settings.get("attack")
    fed = "town" in settings and not settings["town"].get("trickle", False)
    if attack is None or fed or not settings.get("trains"):
        return False
    return "follows" not in attack or "raids" in settings


@dataclass(frozen=True)
class Gift:
    """What the buildings of one opponent bring."""

    player: Player
    buildings: tuple[int, ...]  # The numbers of the objects in the original.
    seconds: int  # So often they bring it.
    levels: dict[str, tuple[int, int, int, int]]  # Food, wood, stone and gold of all buildings together, each time.
    limits: dict[str, tuple[int, int, int, int]]  # With so much of a resource in stock, he gets none of it.
    town: bool = False  # He has a town, which lives by itself while it has villagers enough.

    def a_minute(self, level: str) -> tuple[float, ...]:
        return tuple(amount * MINUTE / self.seconds for amount in self.levels[level])

    def of_one(self, level: str, place: int) -> tuple[int, ...]:
        """Give what the building at this place brings. The units are dealt out one by one, resource after resource."""
        found, dealt = list[int](), 0
        for amount in self.levels[level]:
            turns = range(dealt, dealt + amount)
            found.append(sum(turn % len(self.buildings) == place for turn in turns))
            dealt += amount
        return tuple(found)


def _fielded(player: Player, name: str) -> int:
    """Give the form of a kind that he has on the map, or that which he is told to train. Its price counts."""
    kind = rome_id(name)
    later = later_forms(kind)
    for thing in player.objects:
        if object_name(thing.kind) not in BUILDINGS and (found := _id(object_name(thing.kind))) in later:
            return found
    return kind


def _id(name: str) -> int:
    try:
        return rome_id(name)
    except UnreadableError:  # A thing that Return of Rome does not have.
        return -1


def of_one(player: Player, trains: dict[str, int], names: list[str]) -> list[float]:
    """Give the price of one of them, as they are mixed in what he trains."""
    total = sum(trains[name] for name in names)
    prices = [(trains[name], price(_fielded(player, name))) for name in names]
    return [sum(count * cost[resource] for count, cost in prices) / total for resource in RESOURCES]


def cost(player: Player, settings: Settings, level: str) -> tuple[list[float], float]:
    """Give what one wave of middle size costs on a level, and the seconds between two.

    Whoever also lands pays for the soldiers of the voyages that fall into that time.
    """
    trains, attack = settings.get("trains", {}), settings.get("attack", {})
    ships = [name for name in trains if name in SHIPS]
    soldiers = [name for name in trains if name not in SHIPS | NO_WARSHIPS]
    leave = ships if attack.get("how") == "ships" else soldiers
    values = numbers(level, settings)
    size, pause = (values["gl-wave-size"] + values["gl-largest"]) / 2, values["gl-pause"]
    if raids := settings.get("raids"):
        size, pause = sum(raids["size"][list(SHARES).index(level)]) / 2, round(raids["pause"] * MINUTE)
    found = [size * each for each in of_one(player, trains, leave)]
    if "landing" in settings:
        aboard = values["gl-landing-holds"] * pause / values["gl-landing-rests"]
        found = [one + aboard * each for one, each in zip(found, of_one(player, trains, soldiers), strict=True)]
    return found, pause


def _limit(player: Player, settings: Settings, wave: list[float]) -> tuple[int, int, int, int]:
    """Give the stock at which the gifts stop: the price of one wave, and at least that of the dearest thing."""
    prices = [price(_fielded(player, name)) for name in settings.get("trains", {})]
    food, wood, stone, gold = (max(math.ceil(wave[each]), *(one[each] for one in prices)) for each in RESOURCES)
    return food, wood, stone, gold


def gift(player: Player, mission: str) -> Gift | None:
    """Say what an opponent gets from his buildings, or nothing."""
    settings = all_settings().get(mission, {}).get(str(player.number))
    if settings is None or not gets_resources(settings):
        return None
    buildings = tuple(thing.id for thing in player.objects if object_name(thing.kind) in BUILDINGS)
    if not buildings:
        return None
    rates, limits = dict[str, list[float]](), dict[str, tuple[int, int, int, int]]()
    for level in SHARES:
        wave, pause = cost(player, settings, level)
        rates[level] = [amount * settings.get("gifts", 1) / pause for amount in wave]
        limits[level] = _limit(player, settings, wave)
    least = sum(rates["standard"])
    seconds = max(OFTEN, min(SELDOM, SHARE * len(buildings) / least))
    seconds = math.ceil(max(seconds, len(buildings) / least) / 10) * 10  # Every building brings something.
    levels = {
        level: (round(rate[0] * seconds), round(rate[1] * seconds), round(rate[2] * seconds), round(rate[3] * seconds))
        for level, rate in rates.items()
    }
    return Gift(player, buildings, seconds, levels, limits, "town" in settings)


def trickle(scenario: Scenario, original: Original, numbers_: dict[int, int], mission: str) -> None:
    """Write the triggers: for each building, level and resource one, which gives while the building is his.

    One trigger for each difficulty starts those of its level.
    """
    for player in original.players[1:]:
        if not (given := gift(player, mission)):
            continue
        for level in SHARES:
            payers = _payers(scenario, given, numbers_, level)
            for asked in ON_LEVEL[level]:
                start = new_trigger(scenario, f"{label(player)}: the buildings bring what {level} gets")
                ask_level(start, asked)
                for payer in payers:
                    _ = start.new_effect.activate_trigger(trigger_id=payer)


def _payers(scenario: Scenario, given: Gift, numbers_: dict[int, int], level: str) -> list[int]:
    """Write the triggers of one level, switched off, and return their numbers."""
    player, found = given.player, list[int]()
    for place, building in enumerate(given.buildings):
        for resource, amount in enumerate(given.of_one(level, place)):
            if not amount:
                continue
            gives = new_trigger(scenario, f"{label(player)}: building {place + 1} brings on {level}")
            gives.enabled, gives.looping = False, True
            _ = gives.new_condition.timer(timer=given.seconds)
            _ = gives.new_condition.capture_object(unit_object=numbers_[building], source_player=player.number)
            _ = gives.new_condition.accumulate_attribute(
                quantity=given.limits[level][resource], attribute=resource, source_player=player.number, inverted=1
            )
            if given.town:
                _ = gives.new_condition.own_fewer_objects(
                    quantity=FEW, object_type=CIVILIAN, source_player=player.number
                )
            _ = gives.new_effect.modify_resource(
                quantity=amount, tribute_list=resource, source_player=player.number, operation=ADD
            )
            found.append(gives.trigger_id)
    return found
