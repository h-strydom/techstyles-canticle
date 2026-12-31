"""What opponents.json and its sibling files say of each opponent, and what the three levels of difficulty make of it.

opponents*.json hold the settings for Moderate, from the rules documents. The other levels follow the general
table there ("Difficulty"), and an opponent may have numbers of his own for a level. `PRESSURE` stands above all of
that: one change there reaches every opponent of every campaign, on every level. Every number that the documents do
not name is our own first guess.
"""

import json
import math
import sys
from dataclasses import dataclass
from fnmatch import fnmatchcase
from functools import cache
from importlib.resources import files
from typing import NotRequired, TypedDict, cast

from ror_missions.conversion import kinds, left_out, new_object
from ror_missions.cursor import UnreadableError
from ror_missions.names import object_name

MINUTE = 60
EVERYBODY = 40  # The largest number for a search.
LIGHT = 5  # So many a Light Transport holds.
FILES = "opponents*.json"  # One file would be longer than a file may be.


class Attack(TypedDict, total=False):
    first: float  # Minutes on the timer of the game, as all times.
    pause: float
    size: list[int]  # The first wave and the largest.
    grows: int
    at: list[str]
    how: str  # "skirmish" for mounted archers who shoot and draw back, or "ships".
    siege: int
    siege_waits: bool  # The siege weapons stay at home in the first wave.
    within: int  # Tiles. Who stands farther from home than this is a guard of his place, and never leaves.
    around: list[int]  # A place on the map. `within` counts from it, and not from home.
    waits: bool  # He attacks nobody before he has seen a target.
    follows: str  # He stays at home until the person has this thing of his. Then all of his soldiers go for it.
    follows_all: bool  # Nobody's things that he guards: every one of them, and not only the nearest.
    avoids: list[int]  # A place on the map and a distance in tiles. No target lies there.
    keeps_pace: bool  # His waves keep the pace of his sheet, also on Hard: nothing is added for pressing.
    wall_siege: bool  # Set by the build for who gets siege weapons once he has seen a wall (siege.py).
    on_time: bool  # A wave leaves at its minute, although men of the last one still live.
    after: str  # "town": nothing leaves before the person has a Town Center. "war": `first` counts from the war.
    rival: int  # He goes for this player until he has seen a building of the person, then for him.
    finds: float  # Of who has a rival: at the latest at this minute he goes for the person, seen or not.
    camp: list[int]  # A place on the map. A wave goes there while it sees no target.
    takes_scouts: bool  # Scouts leave with a wave, before all others. Everywhere else they stay at home.
    takes_priests: bool  # Priests leave with a wave.
    stays: list[str]  # Kinds that never leave, such as "slinger": they guard what is at home, as `guards` do.
    leads: str  # The kind that gets a place first, when a wave has fewer places than there are kinds.
    nearest: bool  # A wave takes those who are nearest to where it goes, so that one camp leaves after the other.
    smallest: int  # So few still leave when a wave is late. Without it, as many as the first wave has.
    # Places on the map. Each wave takes the next one, goes there while it sees no target, and then on to the next.
    tour: list[list[int]]
    provoked: bool  # When the person hits him, everybody goes for the person.
    sees: list[int]  # A second place of the person that his ships know (seeing.py).


class Transport(TypedDict, total=False):
    """A transport that sets soldiers ashore beside the camp of the person, again and again."""

    first: float  # Minutes.
    pause: float
    size: int  # So many go aboard at a time.
    siege: int  # So many of them are siege weapons.
    near: int  # Tiles. Only those who are so near to the ship go aboard.
    wood: int  # While a landing still needs wood, a warship is trained only with this much (opponents.py).
    keeps_yards: bool  # His Market, Siege Workshop and farms wait for that wood too, where it would come late.
    room: int  # So many the ship holds: 5 for a Light Transport.
    guards: int  # So many never board: those nearest to what they guard.
    beach: list[int]  # Where it lands, when not at the free beach nearest to its goal.
    other: dict[str, list[int]]  # A second land that it goes to when the person is there: beach, spare, goal.
    both_shores: bool  # Turns `other` on. Without it he lands on the one.
    goal: list[int]  # Where those who are ashore go, when the camp of the person is not on that land.
    escort: bool  # The warships go with the transport.
    harbour: list[int]  # Water beside his barracks, where the ship waits, when one of his docks is far from them.
    moved: list[int]  # He lands only once you have a Town Center here, and are at war if he waits for that.


class Fleet(TypedDict, total=False):
    """Warships that leave beside the waves of an army, or beside nothing."""

    first: float  # Minutes.
    pause: float
    size: int
    at: list[str]


class Town(TypedDict, total=False):
    villagers: int
    gather: list[int]  # Percent of the villagers for food, wood, gold and stone.
    builds: dict[str, int]
    ages: dict[str, float]
    # His villagers farm all mission long: a farm for each, none moves, and his attacks keep to his sheet.
    farming: bool
    # He builds one at minute "latest". With "after" it is "wait" minutes after that of the player fell, when that
    # is sooner, and the level changes the minutes. "starts_with" villagers he has.
    # "lead_on_hard" says outright how many seconds before "latest" he begins to save there. With "paid" he is given
    # what he lacks at his minute (wonder_price.py), so it is begun then, and "lead_on_hard" says only when he saves.
    wonder: dict[str, float]
    # Or: he begins it at once at "x", "y" from what he has, and "builders" villagers build it.
    monument: dict[str, int]
    food: int  # A gift at the start, for a town that could not train its first villager without it.
    wood: int  # A gift at the start, for a town that would have no ships without it.
    stone: int  # A gift at the start, for a town whose soldiers who shoot are Slingers and that mines none.
    crowded: bool  # It finds no land for its Houses, so a trigger gives the room for all it wants (room.py).
    farms_at_once: bool  # His Farms do not wait for 8 villagers: with few of them he has no other food (#4319).
    trickle: bool  # His buildings bring the food of one wave in each pause beside what he gathers (trickle.py).
    forages: bool  # On Hard it goes for food farther away when it has none and may not farm (forage.py).
    weak: bool  # Its sheet calls it weak: it gets no help of ours to use what it gathers (gatherers.py).
    converted: bool  # You are meant to convert it: its last villager ends it, whatever else it has (gives_up.py).


class Scouting(TypedDict):
    """The minute in which a scout sets off to the Discoveries, and the minutes that he waits at each of them."""

    first: float
    waits: float


class Step(TypedDict, total=False):
    """From this minute on his army is better (army.py). `trains` says how many of a kind he wants from then on."""

    minute: float
    researches: list[str]
    instead: dict[str, str]  # A newer kind in place of an older one.
    trains: dict[str, int]  # Kinds on top of those of the start.
    builds: dict[str, int]
    siege: int  # So many siege weapons a wave takes from then on.
    gather: list[int]  # As in a town, from then on.


class Calls(TypedDict):
    """His posts call each other when one is attacked (neighbours.py)."""

    reach: int  # Tiles. So far away he who is called may stand.
    on: NotRequired[str]  # Only on this level of the difficulty.
    keeps: NotRequired[list[list[int]]]  # Posts whose men never leave.
    returns: NotRequired[bool]  # Who came goes home again.


class Paid(TypedDict, total=False):
    """What a level needs so that he can pay for his attacks (economy.py)."""

    villagers: int  # In place of the number of the sheet.
    stretch: float  # So many times the shorter pause, and never longer than the sheet's.
    makers: int  # So many buildings that train can his villagers feed.


class Raids(TypedDict):
    """Small late attacks of who otherwise only guards a thing (raids.py)."""

    first: list[float]  # Minute of the first one, for standard, moderate and hard.
    pause: float
    size: list[list[int]]  # The first and the largest, for standard, moderate and hard.
    grows: int
    keep: int  # So many soldiers never leave.
    home: list[int]  # A place and the tiles around it: where the trained ones wait, inside the walls.


class Patrol(TypedDict):
    """Soldiers who walk a round over his island (patrols.py)."""

    round: list[tuple[int, int]]  # The places, in the order in which they are walked.


class OnHard(TypedDict, total=False):
    """What a town gets on Hard alone (on_hard.py)."""

    ages: list[str]
    researches: list[str]  # Behind the ages, as all that follows.
    builds: dict[str, int]
    trains: dict[str, int]  # Kinds on top of those of all levels, with their number on Hard.


class Settings(TypedDict, total=False):
    """What opponents.json says of one opponent."""

    as_in_930: str  # Why his attacks stay as in version 930: no limit of ships, no new escort order.
    town: Town
    trains: dict[str, int]
    on_hard: OnHard
    guard: dict[str, int]  # So many of a kind near his town, on every level (home_guard.py).
    researches: list[str]
    knows: list[str]  # He has these from the start, as his soldiers on the map show (sure.py).
    most: dict[str, int]  # On no level more of a kind than this: who only replaces what he loses.
    army: list[Step]
    gifts: float  # The part of what a wave of each pause costs that his buildings bring (trickle.py). Without it, all.
    paid: dict[str, Paid]  # Never written by hand: by level (economy.py).
    counted: list[str]  # Never written by hand: what a condition of the mission wants razed (production.py).
    posts: dict[str, int]  # From the map, never written by hand: soldiers of each kind who never leave.
    guards: int
    patrols: Patrol
    attack: Attack
    helps: int  # Tiles. So far his soldiers go to help whoever of his is hit. 25 without it.
    calls: Calls
    levels: dict[str, Attack]
    scouts: dict[str, Scouting]  # By level.
    raids: Raids
    landing: Transport
    fleet: Fleet
    foe: int  # Whom he goes for, when that is not the person. An ally of the person has one.
    sites: list[tuple[int, int]]  # Places for his Wonder, from the map (wonder_sites.py).


@dataclass(frozen=True)
class _Level:
    """The numbers of one level, by the general table of the rules."""

    villagers: float
    minutes: float
    size: float
    ages_later: float


SHARES = {
    "standard": _Level(villagers=2 / 3, minutes=1.5, size=2 / 3, ages_later=3),
    "moderate": _Level(villagers=1, minutes=1, size=1, ages_later=0),
    "hard": _Level(villagers=1.5, minutes=0.75, size=4 / 3, ages_later=-60),  # As soon as he can.
}
# What stands above every opponent who attacks or runs a town, in every campaign and on every level. Minutes, sizes and
# villagers are multiplied, and `ages_later` is added. Two things keep out of it: an army that goes after a stolen thing
# goes as a whole, and on Hard the ages come as early as they can. Less than 1 for the minutes needs a look at Trade,
# where the war may not begin before minute 15.
PRESSURE = _Level(villagers=1, minutes=1, size=1, ages_later=0)
# Where a town stands behind the attacks, they come more often than the sheets say: the pause times this (#4285). It is
# never brought under `SHORTEST` minutes, and Easy keeps more of it. First attacks and sizes stay.
SOONER = {"standard": 0.8, "moderate": 2 / 3, "hard": 1 / 2}
SHORTEST = 2.5
# The wood, gold and stone of a Wonder, what a villager brings of one in a second, and the way there. The last two are
# guesses. The share of the villagers for stone is that of general/wonder.per.
WONDER_PRICE, A_SECOND, WALK, STONE_SHARE = 1000, 0.4, 60, 40
VILLAGER_SECONDS = 25  # So long one villager takes to train, as far as we know.


@cache
def all_settings() -> dict[str, dict[str, Settings]]:
    found: dict[str, dict[str, Settings]] = {}
    named = (each for each in files("ror_missions").iterdir() if fnmatchcase(each.name, FILES))
    for each in sorted(named, key=lambda each: each.name):
        text = each.read_text(encoding="utf-8")
        found |= cast("dict[str, dict[str, Settings]]", json.loads(text))
    return found


@cache
def _ids() -> dict[str, int]:
    """Say which id a thing of the original has in Return of Rome. A building has that of its first form."""
    return {object_name(kind): new_object(kind) for kind in reversed(kinds()) if not left_out(kind)}


# These have names of their own, because the originals do not hold them on every map.
RESEARCHES = {
    **{"Battle Axe": 63, "Wheel": 28, "Woodworking": 107, "Domestication": 81, "Gold Mining": 108, "Toolworking": 46},
    **{"Tool Age": 101, "Bronze Age": 102, "Iron Age": 103, "Leather Armor for Infantry": 40, "Improved Bow": 56},
    **{"Elephant Archers": 61, "War Elephants": 70, "Cavalry": 69, "Broad Sword": 65, "Long Sword": 66},
    **{"Leather Armor for Archers": 41, "Scale Armor for Infantry": 43, "Scale Armor for Archers": 44},
    **{"Leather Armor for Cavalry": 42, "Scale Armor for Cavalry": 45, "Iron Shield": 117, "Heavy Cavalry": 71},
    **{"Metalworking": 51, "Bronze Shield": 47, "Phalanx": 73, "Trireme": 7, "Catapult": 54},
    **{"Chariot Archer": 59, "Horse Archer": 60, "Chariot": 68, "Ballista": 58, "War Galley": 5, "Composite Bow": 57},
    **{"Watch Tower": 16},
}


def rome_id(name: str) -> int:
    if name not in _ids():
        raise UnreadableError(f"opponents.json names `{name}`, and we do not know it.")
    return _ids()[name]


def _rounded(value: float) -> int:
    return max(1, round(value))


def _attack_on(level: str, settings: Settings) -> Attack:
    """Return the attack with the numbers of a level. What the opponent has for it himself comes first."""
    attack, share = settings.get("attack", {}), SHARES[level]
    if "follows" in attack:
        return {**attack, "size": [EVERYBODY, EVERYBODY]}
    first, last = attack.get("size", [1, 1])
    general = Attack(
        first=attack.get("first", 0) * share.minutes,
        pause=attack.get("pause", 5) * share.minutes,
        size=[_rounded(first * share.size), _rounded(last * share.size)],
    )
    if (few := attack.get("smallest")) is not None:  # Fewer on the lowest level, and never more on the highest.
        general["smallest"] = min(few, max(1, _rounded(few * share.size)))
    his: Attack = {**attack, **general, **settings.get("levels", {}).get(level, {})}
    return {**his, "pause": _sooner(level, settings, his.get("pause", 0))}


def presses(settings: Settings) -> bool:
    """Say whether his attacks come more often than his sheet says, and grow late on Hard.

    Only where a town stands behind them. A weak town stays as it was, and so does who farms or saves for a goal of
    his own, or keeps the pace of his sheet: the trade, the tributes and the stories. So does an army that goes after a
    stolen thing.
    """
    town, attack = settings.get("town"), settings.get("attack", {})
    if town is None or town.get("weak") or town.get("farming") or "wonder" in town:
        return False
    kept = attack.get("after") == "war" or attack.get("keeps_pace")
    return not ("follows" in attack or kept)


def _sooner(level: str, settings: Settings, pause: float) -> float:
    """Shorten a pause in minutes."""
    if not presses(settings):
        return pause
    stretch = settings.get("paid", {}).get(level, {}).get("stretch", 1)
    return min(pause, max(pause * SOONER[level], min(pause, SHORTEST)) * stretch)


def numbers(level: str, settings: Settings) -> dict[str, int]:
    """Give every number that a level changes, under the name of its goal in the script."""
    share, town, attack = SHARES[level], settings.get("town", {}), _attack_on(level, settings)
    paid = settings.get("paid", {}).get(level, {})
    villagers = paid.get("villagers") or _rounded(town.get("villagers", 0) * share.villagers * PRESSURE.villagers)
    first, largest = attack.get("size", [1, 1])
    if "follows" not in attack:
        first, largest = (_rounded(number * PRESSURE.size) for number in (first, largest))
    posts = settings.get("posts", {})  # They count against a number, so it grows by them.
    most = settings.get("most", {})
    soldiers = [
        min(
            (_rounded(number * share.size * PRESSURE.size) if number else 0) + posts.get(name, 0),  # 0: only replaced.
            most.get(name, sys.maxsize),
        )
        for name, number in settings.get("trains", {}).items()
    ]
    siege = attack.get("siege", 0)
    minute = MINUTE * PRESSURE.minutes
    later = share.ages_later + PRESSURE.ages_later
    return {
        "gl-villagers-wanted": villagers,
        "gl-farms-wanted": _farms(town, villagers),
        **{f"gl-wanted-{place}": number for place, number in enumerate(soldiers, start=1)},
        "gl-first": round(attack.get("first", 0) * minute),
        "gl-pause": round(attack.get("pause", 0) * minute),
        "gl-wave-size": first,
        "gl-largest": largest,
        # With a first wave larger than all later ones, `smallest` is that of the later ones (waves.py).
        "gl-smallest": 1 if "follows" in attack else first if first > largest else attack.get("smallest", first),
        "gl-siege": 0 if attack.get("siege_waits") else siege,
        **({"gl-siege-later": siege} if attack.get("siege_waits") else {}),
        **{
            f"gl-{age.lower().replace(' ', '-')}": max(0, round((when + later) * MINUTE))
            for age, when in town.get("ages", {}).items()
        },
        **_wonder(town, level, share.minutes * minute, villagers),
        **_finds(settings, share.minutes * minute),
        **_scouted(settings, level, minute),
        **_shipped(settings, level, minute),
    }


def _shipped(settings: Settings, level: str, minute: float) -> dict[str, int]:
    """Give the times and sizes of a transport and of a fleet. Both follow the general table."""
    found: dict[str, int] = {}
    share = SHARES[level]
    for name, his in (("landing", settings.get("landing")), ("fleet", settings.get("fleet"))):
        if his is not None:
            found[f"gl-{name}-starts"] = round(his.get("first", 0) * share.minutes * minute)
            found[f"gl-{name}-rests"] = round(_sooner(level, settings, his.get("pause", 5) * share.minutes) * minute)
            holds = _rounded(his.get("size", 1) * share.size * PRESSURE.size)
            found[f"gl-{name}-holds"] = min(holds, his.get("room", LIGHT)) if name == "landing" else holds
    return found


def _farms(town: Town, villagers: int) -> int:
    """Whoever farms needs a farm for each villager who gathers food, because a farm holds one."""
    if town.get("farming"):
        return villagers * town.get("gather", [100])[0] // 100
    return villagers // 3


def _wonder(town: Town, level: str, minute: float, villagers: int) -> dict[str, int]:
    """Give the times of a Wonder, and how long before its minute he has to gather for it."""
    if "wonder" not in town:
        return {}
    # Without "after" nobody's Wonder moves his, and his minute is the same on every level.
    follows = "after" in town["wonder"]
    whens, long = (("wait", "latest"), minute) if follows else (("latest",), MINUTE)
    times = {f"gl-wonder-{when}": round(town["wonder"][when] * long) for when in whens}
    has = int(town["wonder"].get("starts_with", villagers))
    lead = _lead(times["gl-wonder-latest"], has, villagers)
    if level == "hard":  # Where more villagers at the start would have him begin to save earlier (#4287).
        lead = int(town["wonder"].get("lead_on_hard", lead))
    return {**times, "gl-wonder-lead": lead}


def _finds(settings: Settings, minute: float) -> dict[str, int]:
    attack = settings.get("attack", {})
    return {"gl-finds-at": round(attack.get("finds", 0) * minute)} if "finds" in attack else {}


def _lead(minute: int, has: int, wanted: int) -> int:
    """Give the seconds before its minute in which he begins to save for a Wonder.

    He saves with the villagers that he has by then, because hardly any come while he does. So an early start leaves him
    few, and a late one little time. He takes the latest start that is in time, or else the one that is ready first.
    """

    def there(begins: int) -> int:
        miners = max(1, min(wanted, has + begins // VILLAGER_SECONDS) * STONE_SHARE // 100)
        return begins + WALK + math.ceil(WONDER_PRICE / (miners * A_SECOND))

    starts = range(minute + 1)
    in_time = [begins for begins in starts if there(begins) <= minute]
    return minute - (in_time[-1] if in_time else min(starts, key=there))


def _scouted(settings: Settings, level: str, minute: float) -> dict[str, int]:
    if "scouts" not in settings:
        return {}
    his = settings["scouts"][level]
    return {"gl-scout-leaves": round(his["first"] * minute), "gl-scout-waits": round(his["waits"] * minute)}
