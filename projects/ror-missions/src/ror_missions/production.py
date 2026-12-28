"""Gives a town of Hard as many buildings that train as its economy can feed, and more soldiers with them.

The owner, 2026-12-28, after playing: a combat town with a full economy should push for 4 or 5 buildings that train, a
smaller one for fewer and a larger one for more (#4286). By the villagers that work: up to 10, two; up to 18, three;
up to 26, four; up to 34, five; beyond, six. They train at once, and each number of the sheet grows by a quarter for
every building that he goes for beyond two. What the sheet builds stays the least.

Only kinds that he trains from the start, so that the mission and his age allow them, the ones he uses most first. One
building at a time, and only with wood to spare, so that villagers, Farms and soldiers are paid first. Only on Hard,
and only where his attacks press (settings.py).
"""

import re

from ror_missions.our_scripts import Rules
from ror_missions.settings import Settings, presses, rome_id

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
ECONOMY = ((0, 2), (11, 3), (19, 4), (27, 5), (35, 6))
AT_ONCE = 14  # Actions of one rule.
WANTED = r"g:< gl-wanted-(\d+)"
SPARE_WOOD = 300  # The dearest of these buildings costs 200, so a Farm or a House can still be paid.
TARGET, MAKERS, BUILT, PART, OVER, MORE = 500, 501, 502, 503, 504, 510  # Goals. `MORE` is one for each kind.


def _maker(kind: str) -> str | None:
    return next((building for building, kinds in TRAINS_AT.items() if kind in kinds), None)


def weights(settings: Settings) -> dict[str, int]:
    """Count for each building how many of its soldiers he wants at the start. A town by sea has Docks alone."""
    attack = settings.get("attack", {})
    town = settings.get("town")
    if town is None or "monument" in town or not presses(settings) or not (attack or "landing" in settings):
        return {}
    by_sea = attack.get("how") == "ships"
    found = dict[str, int]()
    for kind, number in settings.get("trains", {}).items():
        if (building := _maker(kind)) and (building == "Dock") == by_sea:
            found[building] = found.get(building, 0) + max(number, 1)
    return found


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
    for villagers, target in ECONOMY[1:]:
        rules.rule([HARD, f"up-compare-goal gl-villagers c:>= {villagers}"], [f"set-goal gl-target {target}"])
    rules.rule([HARD], ["set-goal gl-makers 0", "set-goal gl-built 0"])
    for building in found:
        count = f"up-get-fact building-type-count-total {rome_id(building)} gl-part"
        rules.rule([HARD], [count, "up-modify-goal gl-makers g:+ gl-part"])
    pending = [f"up-pending-objects c: {rome_id(each)} < 1" for each in found]
    wanted = order(found)
    for place, building in enumerate(wanted):
        kind = rome_id(building)
        facts = [HARD, "goal gl-built 0", "up-compare-goal gl-makers g:< gl-target", *pending, *waits]
        facts += [f"building-type-count-total {kind} < {wanted[: place + 1].count(building)}"]
        rules.rule(
            [*facts, f"wood-amount >= {SPARE_WOOD}", f"can-build {kind}"], [f"build {kind}", "set-goal gl-built 1"]
        )
    return "\n".join(rules.lines)


def train_more(rules: Rules, settings: Settings, kinds: list[str], written: int) -> None:
    """Have the rules that train go up to more with the buildings that he goes for.

    `kinds` are those that he trains, in the order of their goals. The rules that train stand from line `written` on.
    They are written again with numbers that follow those of the sheet, and are larger on Hard.
    """
    training = rules.lines[written:]
    places = sorted({int(str(found[1])) for line in training for found in re.finditer(WANTED, line)})
    if not places or not weights(settings):
        return
    del rules.lines[written:]
    rules.constant("gl-over", OVER)
    for place in places:
        rules.constant(f"gl-more-{place}", MORE + place)
    for start in range(0, len(places), AT_ONCE):
        some = places[start : start + AT_ONCE]
        rules.rule(["true"], [f"up-modify-goal gl-more-{place} g:= gl-wanted-{place}" for place in some])
    rules.rule([HARD], ["up-modify-goal gl-over g:= gl-target", "up-modify-goal gl-over c:- 2"])
    for place in places:
        # Whoever only replaces what he loses keeps his number, and so does a transport.
        if _maker(kinds[place - 1]) and kinds[place - 1] not in settings.get("most", {}):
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
