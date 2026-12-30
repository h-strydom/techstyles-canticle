"""Gives a town of Hard as many buildings that train as its economy can feed, and more soldiers with them.

The owner, 2026-12-28, after playing: a combat town with a full economy should push for 4 or 5 buildings that train, a
smaller one for fewer and a larger one for more (#4286). By the villagers that work: up to 15, two; up to 22, three;
up to 32, four; up to 39, five; from 40, six, which only the largest towns reach. They train at once, and each number
of the sheet grows by a quarter for every building that he goes for beyond two. What the sheet builds stays the least.

Only kinds that he trains from the start, so that the mission and his age allow them, the ones he uses most first. One
building at a time, and only with wood to spare, so that villagers, Farms and soldiers are paid first. Only on Hard,
and only where his attacks press (settings.py).
"""

import re
from collections.abc import Iterable

from ror_missions.names import object_name
from ror_missions.originals import Original
from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings, numbers, presses, rome_id
from ror_missions.surplus import RICH
from ror_missions.trickle import SHIPS

HARD = "difficulty <= 1"
TRAINS_AT = {
    "Barracks": ("Clubman", "Axeman", "Short Swordsman", "Broad Swordsman", "Long Swordsman", "Slinger"),
    "Archery Range": (
        *("Bowman", "Improved Bowman", "Composite Bowman"),
        *("Chariot Archer", "Horse Archer", "Elephant Archer"),
    ),
    "Stable": ("Scout", "Chariot", "Cavalry", "Heavy Cavalry", "Cataphract", "War Elephant", "Camel Rider"),
    "Academy": ("Hoplite", "Phalanx", "Centurion"),
    "Siege Workshop": ("Stone Thrower", "Catapult", "Ballista"),
    "Dock": ("Scout Ship", "War Galley", "Trireme", "Fire Galley", "Catapult Trireme"),
}
# From so many working villagers on he goes for so many buildings.
ECONOMY = ((0, 2), (16, 3), (23, 4), (33, 5), (40, 6))
AT_ONCE = 14  # Actions of one rule.
WANTED = r"g:< gl-wanted-(\d+)"
SPARE_WOOD = 300  # The dearest of these buildings costs 200, so a Farm or a House can still be paid.
# Goals, all under 512: that is the limit of the older game, and nobody has shown more for Return of Rome.
TARGET, MAKERS, BUILT, PART, OVER, ROOM, RESERVE, MORE = 249, 250, 251, 252, 253, 254, 255, 256  # `MORE` and on.
SHIPS_OUT = 290  # And three more, for the search that counts the ships of the waves that are out.
# What grows with the buildings. Siege weapons, healers and transports keep the numbers of the sheet.
GROWS = frozenset(name for building, names in TRAINS_AT.items() if building != "Siege Workshop" for name in names)


def _maker(kind: str) -> str | None:
    return next((building for building, kinds in TRAINS_AT.items() if kind in kinds), None)


def weights(settings: Settings) -> dict[str, int]:
    """Count for each building how many of its soldiers he wants at the start. A town by sea has Docks alone."""
    attack = settings.get("attack", {})
    town = settings.get("town")
    if town is None or "monument" in town or not presses(settings) or not (attack or "landing" in settings):
        return {}
    by_sea, razed = attack.get("how") == "ships", settings.get("counted", [])
    found = dict[str, int]()
    for kind, number in settings.get("trains", {}).items():
        if (building := _maker(kind)) and (building == "Dock") == by_sea and building not in razed:
            found[building] = found.get(building, 0) + max(number, 1)
    return found


def razed_by_condition(original: Original, number: int) -> list[str]:
    """Name the buildings that train and the soldiers that a condition of the mission wants razed or killed."""
    return sorted(
        {
            object_name(condition.object_kind)
            for player in original.players
            for condition in player.conditions
            if condition.player == number and condition.kind in {"destroy all", "destroy several"}
        }
    )


def order(found: dict[str, int]) -> list[str]:
    """Give the buildings in the order in which he goes for them: each takes a share of his soldiers off the others."""
    built = list[str]()
    for _ in range(ECONOMY[-1][1]):
        built.append(max(found, key=lambda each: found[each] / (built.count(each) + 1)))
    return built


def build(settings: Settings, waits: list[str]) -> str:
    """Return the rules that build. `waits` is what stands before wood that a transport needs."""
    if not (found := weights(settings)):
        return ""
    rules = Rules()
    for name, goal in {"gl-target": TARGET, "gl-makers": MAKERS, "gl-built": BUILT, "gl-part": PART}.items():
        rules.constant(name, goal)
    rules.rule([HARD], [f"set-goal gl-target {ECONOMY[0][1]}"])
    feeds = settings.get("paid", {}).get("hard", {}).get("makers", ECONOMY[-1][1])  # What his villagers can feed.
    for villagers, target in ((least, min(target, feeds)) for least, target in ECONOMY[1:]):
        rules.rule([HARD, f"up-compare-goal gl-villagers c:>= {villagers}"], [f"set-goal gl-target {target}"])
    rules.rule([HARD], ["set-goal gl-makers 0", "set-goal gl-built 0"])
    razed = [each for each in settings.get("counted", []) if each in TRAINS_AT]
    for building in [*found, *razed]:  # What stands counts, also where no other one is added.
        count = f"up-get-fact building-type-count-total {rome_id(building)} gl-part"
        rules.rule([HARD], [count, "up-modify-goal gl-makers g:+ gl-part"])
    pending = [f"up-pending-objects c: {rome_id(each)} < 1" for each in found]
    wanted = order(found)
    docks = max(2, settings.get("town", {}).get("builds", {}).get("Dock", 0))  # More than his ships ever need.
    docks = len(wanted) if "as_in_930" in settings else docks
    for place, building in enumerate(wanted):
        if building == "Dock" and wanted[: place + 1].count(building) > docks:
            continue
        kind = rome_id(building)
        facts = [HARD, "goal gl-built 0", "up-compare-goal gl-makers g:< gl-target", *pending, *waits]
        facts += [f"building-type-count-total {kind} < {wanted[: place + 1].count(building)}"]
        rules.rule(
            [*facts, f"wood-amount >= {SPARE_WOOD}", f"can-build {kind}"], [f"build {kind}", "set-goal gl-built 1"]
        )
    return "\n".join(rules.lines)


def by_sea(settings: Settings, kinds: Iterable[str]) -> list[str]:
    """Name those of `kinds` that are the ships of his waves: none where his waves walk.

    He owns no more of them than the sheet says for the level, and those of one wave that is out. With more they took
    the wood of his landings.
    """
    if settings.get("attack", {}).get("how") != "ships":
        return []
    return [kind for kind in kinds if kind in SHIPS]


def extra(settings: Settings) -> int:
    """Give how many soldiers and ships a rich town of Hard trains beyond the numbers of its sheet, at the most."""
    if not weights(settings):
        return 0
    feeds = settings.get("paid", {}).get("hard", {}).get("makers", ECONOMY[-1][1])
    over = min(ECONOMY[-1][1], feeds)  # The buildings less two, and two more for who is rich.
    found = numbers("hard", settings)
    wanted = {kind: found[f"gl-wanted-{place}"] for place, kind in enumerate(settings.get("trains", {}), 1)}
    for step in settings.get("army", []):  # What a step adds grows too.
        for kind, number in step.get("trains", {}).items():
            wanted[kind] = wanted.get(kind, 0) + number
    most = {*settings.get("most", {}), *settings.get("counted", [])}
    ships = by_sea(settings, wanted)
    out = found["gl-largest"] if ships else 0
    return out + sum(number * over // 4 for kind, number in wanted.items() if kind in GROWS - most - set(ships))


def train_more(rules: Rules, settings: Settings, kinds: list[str], written: int) -> None:
    """Have the rules that train go up to more with the buildings that he goes for.

    `kinds` are those that he trains, in the order of their goals. The rules that train stand from line `written` on.
    They are written again with numbers that follow those of the sheet, and are larger on Hard. The extra soldiers
    stop while his free places in the population are no more than what the others still lack, so that siege weapons,
    healers and transports are not crowded out.
    """
    training = rules.lines[written:]
    places = sorted({int(str(found[1])) for line in training for found in re.finditer(WANTED, line)})
    if not places or not weights(settings):
        return
    del rules.lines[written:]
    for name, goal in {"gl-over": OVER, "gl-room": ROOM, "gl-reserve": RESERVE}.items():
        rules.constant(name, goal)
    for place in places:
        rules.constant(f"gl-more-{place}", MORE + place)
    for start in range(0, len(places), AT_ONCE):
        some = places[start : start + AT_ONCE]
        rules.rule(["true"], [f"up-modify-goal gl-more-{place} g:= gl-wanted-{place}" for place in some])
    rules.rule([HARD], ["up-modify-goal gl-over g:= gl-target", "up-modify-goal gl-over c:- 2"])
    rules.rule([HARD, *RICH], ["up-modify-goal gl-over c:+ 2"])  # A rich town keeps half a sheet more.
    # Whoever only replaces what he loses keeps his number.
    most = {*settings.get("most", {}), *settings.get("counted", [])}
    ships = by_sea(settings, [kinds[place - 1] for place in places])
    grown = [place for place in places if kinds[place - 1] in GROWS - most - set(ships)]
    _room(rules, [place for place in places if place not in grown])
    if ships:
        _ships_out(rules, kinds.index(ships[0]) + 1)
    for place in grown:
        rules.rule(
            [HARD],
            [
                f"up-modify-goal gl-part g:= gl-wanted-{place}",
                "up-modify-goal gl-part g:* gl-over",
                "up-modify-goal gl-part c:/ 4",
                f"up-modify-goal gl-more-{place} g:+ gl-part",
            ],
        )
    rules.lines += [re.sub(WANTED, r"g:< gl-more-\1", line) for line in training]


def _ships_out(rules: Rules, place: int) -> None:
    """Let him make up on Hard for the ships of one wave that is out, for the kind of this place."""
    rules.constant("gl-ships-out", SHIPS_OUT)
    search = [
        "up-full-reset-search",
        "up-find-local c: warship-class c: 40",
        "up-remove-objects search-local object-data-group-flag != wave",
        "up-get-search-state gl-ships-out",
    ]
    rules.rule([HARD], search)
    more = ["up-modify-goal gl-ships-out g:min gl-largest", f"up-modify-goal gl-more-{place} g:+ gl-ships-out"]
    rules.rule([HARD], more)


def _room(rules: Rules, kept: list[int]) -> None:
    """Stop the extra soldiers when the free places are only those that the kinds of `kept` still lack."""
    if not kept:
        return
    free = [
        "up-get-fact population-headroom 0 gl-room",
        "up-get-fact housing-headroom 0 gl-part",
        "up-modify-goal gl-room g:+ gl-part",
        "set-goal gl-reserve 0",
    ]
    rules.rule([HARD], free)
    for place in kept:
        lacks = [
            f"up-modify-goal gl-part g:= gl-wanted-{place}",
            f"up-modify-goal gl-part g:- gl-count-{place}",
            "up-modify-goal gl-part c:max 0",
        ]
        rules.rule([HARD], [*lacks, "up-modify-goal gl-reserve g:+ gl-part"])
    rules.rule([HARD, "up-compare-goal gl-room g:<= gl-reserve"], ["set-goal gl-over 0"])
