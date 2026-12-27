"""Makes the army of an opponent better as the mission goes on, in the steps that his settings name under `army`.

From the minute of a step on he researches its technologies. A kind under `instead` is trained in place of an older one:
both count against the number of the older one, which is trained again only when the newer one cannot be. A kind under
`trains` comes on top. The minutes and numbers follow the level by the general table, as all others do.

The waves come first, and nobody ever waits for an upgrade. He pays only when no wave of his is out and the food for
three whole waves of the largest size stays over. A building that trains his soldiers researches, or trains a kind on
top, only when its line is full and it is done before the next wave leaves. What comes on top also waits until the next
wave stands ready. An age comes before upgrades: from a little before its minute, and as long as he can begin it and has
not, he researches none.

With little income he therefore buys nothing.
"""

from collections.abc import Mapping

from ror_missions.limits import later_forms
from ror_missions.our_scripts import Rules
from ror_missions.settings import MINUTE, PRESSURE, SHARES, Settings, Step, numbers, rome_id

# The goals of this part.
STEP, AGING, AGE_DUE = 170, 171, 172
WANTED = 176  # One number for each kind from here on, that no earlier step knows.
AHEAD = 3 * MINUTE  # So long before an age is due he begins to keep for it.
ACTIONS = 16  # So many of a step go into one rule.
COUNTS = 50  # The numbers of the goals that count each kind, from 51 on.
FORM = 96  # The goal for the count of one later form.
NOT_OUT = "up-group-size c: wave < 1"  # No wave of his is out, so its soldiers are not counted as ready.
SPARE = "up-compare-goal gl-ready g:>= gl-wave-size"  # The next wave stands ready.
UNTIL_NEXT = 173  # The goal for the seconds until the next wave.
SOLDIER = 50  # Food of a Clubman.
RESERVE = 3  # So many of the largest waves he can still replace after he has paid. The model in the tests needs it.
# The seconds that a research or a kind on top keeps a building busy that also trains soldiers of the start.
BUSY = {
    **{"Battle Axe": ("Barracks", 40), "Broad Sword": ("Barracks", 90), "Long Sword": ("Barracks", 90)},
    **{"Improved Bow": ("Archery Range", 45), "Composite Bow": ("Archery Range", 100)},
    "Chariot Archer": ("Archery Range", 40),
}
BUILDINGS = {"Barracks": ("Clubman", "Short Swordsman", "Slinger"), "Archery Range": ("Bowman", "Improved Bowman")}
# Food of each research of a step, and of each kind that comes on top, by the game's data.
PRICES = {
    **{"Battle Axe": 100, "Toolworking": 100, "Wheel": 175, "Gold Mining": 120, "Domestication": 150},
    **{"Improved Bow": 140, "Composite Bow": 180, "Leather Armor for Infantry": 75, "Leather Armor for Archers": 100},
    **{"Broad Sword": 140, "Long Sword": 240, "Scale Armor for Infantry": 100, "Scale Armor for Archers": 125},
    **{"Metalworking": 200, "Bronze Shield": 150},
    **{"Chariot": 40, "Chariot Archer": 40, "War Elephant": 170, "Stone Thrower": 0, "Hoplite": 60},
}


def kinds(settings: Settings) -> list[str]:
    """Name all kinds that he trains, those of the start first."""
    found = dict.fromkeys(settings.get("trains", {}))
    for step in settings.get("army", []):
        found |= dict.fromkeys((*step.get("instead", {}), *step.get("trains", {})))
    return list(found)


def brings_siege(settings: Settings) -> bool:
    """Say whether a later step gives his waves siege weapons."""
    return any(step.get("siege") for step in settings.get("army", []))


def on_level(level: str, step: Step) -> tuple[int, dict[str, int], int]:
    """Give the second in which a step comes, how many of each kind it wants, and the siege weapons of a wave."""
    share = SHARES[level]

    def many(count: int) -> int:
        return max(1, round(count * share.size * PRESSURE.size)) if count else 0

    second = round(step.get("minute", 0) * share.minutes * PRESSURE.minutes * MINUTE)
    return second, {name: many(count) for name, count in step.get("trains", {}).items()}, many(step.get("siege", 0))


def _steps(rules: Rules, settings: Settings, levels: Mapping[str, str]) -> None:
    places = {name: place for place, name in enumerate(kinds(settings), start=1)}
    for number, step in enumerate(settings.get("army", []), start=1):
        for level, fact in levels.items():
            second, wanted, siege = on_level(level, step)
            actions = [f"set-goal gl-step {number}"]
            actions += [f"set-goal gl-wanted-{places[name]} {count}" for name, count in wanted.items()]
            actions += [f"set-goal gl-siege {siege}"] if "siege" in step else []
            actions += [
                f"set-strategic-number sn-{name}-gatherer-percentage {part}"
                for name, part in zip(("food", "wood", "gold", "stone"), step.get("gather", []), strict=False)
            ]
            when = [fact, f"up-compare-goal gl-time c:>= {second}"]
            for start in range(0, len(actions), ACTIONS):
                last = start + ACTIONS >= len(actions)
                rules.rule(when, [*actions[start : start + ACTIONS], *(["disable-self"] if last else [])])


def _age(rules: Rules, settings: Settings, levels: Mapping[str, str], researches: Mapping[str, int]) -> None:
    """Set `gl-aging` while the last age of his town is due he can begin it and has not."""
    rules.rule(["true"], ["set-goal gl-aging 0"])
    if not (ages := settings.get("town", {}).get("ages", {})):
        return
    age = max(ages, key=lambda name: ages[name])
    for level, fact in levels.items():
        due = max(0, numbers(level, settings)[f"gl-{age.lower().replace(' ', '-')}"] - AHEAD)
        rules.rule([fact], [f"set-goal gl-age-due {due}", "disable-self"])
    waiting = [
        "up-compare-goal gl-time g:>= gl-age-due",
        f"up-research-status c: {researches[age]} == research-available",
    ]
    rules.rule(waiting, ["set-goal gl-aging 1"])


def price(name: str, level: str, settings: Settings) -> int:
    """Give the food that must be there on a level: the price, and what replaces the largest waves."""
    return PRICES[name] + RESERVE * numbers(level, settings)["gl-largest"] * SOLDIER


def _idle(name: str, settings: Settings) -> list[str]:
    """Say when a building that trains his soldiers can spare the time."""
    if name not in BUSY:
        return []
    building, seconds = BUSY[name]
    full = [
        f"up-compare-goal gl-count-{place} g:>= gl-wanted-{place}"
        for place, kind in enumerate(settings.get("trains", {}), start=1)
        if kind in BUILDINGS[building]
    ]
    return [f"up-compare-goal gl-until-next c:>= {seconds}", *full]


def _paid(name: str, settings: Settings, levels: Mapping[str, str]) -> list[list[str]]:
    """Give for each level the facts before a research or a kind on top."""
    return [
        [NOT_OUT, *_idle(name, settings), fact, f"food-amount >= {price(name, level, settings)}"]
        for level, fact in levels.items()
    ]


def grow(rules: Rules, settings: Settings, levels: Mapping[str, str], researches: Mapping[str, int]) -> None:
    """Write the rules of the steps. They stand in front of the rules that train."""
    if not settings.get("army"):
        return
    goals = {"gl-step": STEP, "gl-aging": AGING, "gl-age-due": AGE_DUE, "gl-until-next": UNTIL_NEXT}
    for name, value in goals.items():
        rules.constant(name, value)
    later = [(place, name) for place, name in enumerate(kinds(settings), start=1) if name in _on_top(settings)]
    for place, _ in later:
        rules.constant(f"gl-wanted-{place}", WANTED + place)
    start = ["set-goal gl-step 0", *(f"set-goal gl-wanted-{place} 0" for place, _ in later), "disable-self"]
    rules.rule(["true"], start)
    until = ["up-modify-goal gl-until-next g:= gl-next-wave", "up-modify-goal gl-until-next g:- gl-time"]
    rules.rule(["true"], until)
    _steps(rules, settings, levels)
    _age(rules, settings, levels, researches)
    for number, step in enumerate(settings.get("army", []), start=1):
        reached = f"up-compare-goal gl-step c:>= {number}"
        for name, wanted in step.get("builds", {}).items():
            kind = rome_id(name)
            rules.rule(
                [reached, f"building-type-count-total {kind} < {wanted}", f"can-build {kind}"], [f"build {kind}"]
            )
        for name in step.get("researches", []):
            research = researches[name]
            for facts in _paid(name, settings, levels):
                rules.rule([reached, "goal gl-aging 0", *facts, f"can-research {research}"], [f"research {research}"])


def _on_top(settings: Settings) -> set[str]:
    """Name the kinds that come beside the army of the start, and not in place of one of it."""
    return {name for step in settings.get("army", []) for name in step.get("trains", {})}


def _replaced(settings: Settings) -> dict[str, tuple[str, int]]:
    """Give for each newer kind the older one whose place it takes, and the step from which on."""
    return {
        new: (old, number)
        for number, step in enumerate(settings.get("army", []), start=1)
        for new, old in step.get("instead", {}).items()
    }


def _places(settings: Settings) -> dict[str, int]:
    return {name: place for place, name in enumerate(kinds(settings), start=1)}


def count(rules: Rules, settings: Settings) -> None:
    """Count each kind in all its forms, and a newer kind with the older one too. This stands before the steps."""
    rules.constant("gl-form", FORM)
    places = _places(settings)
    for name, place in places.items():
        kind = rome_id(name)
        rules.constant(f"gl-count-{place}", COUNTS + place)
        facts = [f"up-get-fact unit-type-count-total {kind} gl-count-{place}"]
        for form in sorted(later_forms(kind)):  # What he has upgraded counts against the number as well.
            facts += [
                f"up-get-fact unit-type-count-total {form} gl-form",
                f"up-modify-goal gl-count-{place} g:+ gl-form",
            ]
        rules.rule(["true"], facts)
    for new, (old, _) in _replaced(settings).items():
        rules.rule(["true"], [f"up-modify-goal gl-count-{places[old]} g:+ gl-count-{places[new]}"])


def train(rules: Rules, settings: Settings, ready: list[str], levels: Mapping[str, str]) -> None:
    """Write the rules that train, for an opponent whose army grows. `ready` holds what stands before every soldier."""
    places, replaced = _places(settings), _replaced(settings)
    newer = {old: (new, number) for new, (old, number) in replaced.items()}
    for name, place in places.items():
        kind = rome_id(name)
        counted = places[replaced[name][0]] if name in replaced else place
        facts = [*ready, f"up-compare-goal gl-count-{counted} g:< gl-wanted-{counted}"]
        if name in replaced:
            facts.append(f"up-compare-goal gl-step c:>= {replaced[name][1]}")
        if name in newer:
            new, number = newer[name]
            facts.append(f"or (up-compare-goal gl-step c:< {number}) (not (can-train {rome_id(new)}))")
        extra = name in _on_top(settings)
        for paid in _paid(name, settings, levels) if extra else [[]]:
            spare = [SPARE, *paid] if extra else []
            rules.rule([*facts, *spare, f"can-train {kind}"], [f"train {kind}"])
