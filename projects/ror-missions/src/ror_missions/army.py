"""Makes the army of an opponent better as the mission goes on, in the steps that his settings name under `army`.

From the minute of a step on he has its technologies: his script sends a signal, and a trigger researches for him
(sure.py), so they surely come and take nothing from a wave. A kind under `instead` is trained in place of an older one:
both count against the number of the older one, which is trained again only when the newer one cannot be. A kind under
`trains` comes on top. The minutes and numbers follow the level by the general table, as all others do.

The waves come first also for what comes on top, which he pays for. He trains one only while food for one whole wave
of the largest size, and a fifth more, stays over, and only one of a kind at a time.
"""

from collections.abc import Mapping

from ror_missions.gatherers import balances, forgotten
from ror_missions.limits import later_forms
from ror_missions.our_scripts import Rules
from ror_missions.settings import MINUTE, PRESSURE, SHARES, Settings, Step, numbers, rome_id
from ror_missions.signals import step_signal

# The goals of this part.
STEP = 170
WANTED = 176  # One number for each kind from here on, that no earlier step knows.
ACTIONS = 15  # So many of a step go into one rule.
COUNTS = 50  # The numbers of the goals that count each kind, from 51 on.
SOLDIER = 60  # Food of a Clubman, and a fifth to spare. With less, the model in the tests has a late wave.
# A kind that shares a building with soldiers of the start waits until a second one stands, which its step builds.
SECOND = {"Chariot Archer": "Archery Range"}
# Food of each kind that comes on top, by the game's data.
PRICES = {"Chariot": 40, "Chariot Archer": 40, "War Elephant": 170, "Stone Thrower": 0, "Hoplite": 60}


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


def _steps(rules: Rules, settings: Settings, levels: Mapping[str, str], number_of_player: int) -> None:
    places = {name: place for place, name in enumerate(kinds(settings), start=1)}
    for number, step in enumerate(settings.get("army", []), start=1):
        for level, fact in levels.items():
            second, wanted, siege = on_level(level, step)
            actions = [f"set-goal gl-step {number}"]
            actions += [f"set-signal {step_signal(number, number_of_player)}"] if step.get("researches") else []
            actions += [f"set-goal gl-wanted-{places[name]} {count}" for name, count in wanted.items()]
            actions += [f"set-goal gl-siege {siege}"] if "siege" in step else []
            actions += [
                f"set-strategic-number sn-{name}-gatherer-percentage {part}"
                for name, part in zip(("food", "wood", "gold", "stone"), step.get("gather", []), strict=False)
            ]
            actions += forgotten() if "gather" in step and balances(settings) else []
            when = [fact, f"up-compare-goal gl-time c:>= {second}"]
            for start in range(0, len(actions), ACTIONS):
                last = start + ACTIONS >= len(actions)
                rules.rule(when, [*actions[start : start + ACTIONS], *(["disable-self"] if last else [])])


def price(name: str, level: str, settings: Settings) -> int:
    """Give the food that must be there on a level: the price, and what replaces the largest wave."""
    return PRICES[name] + numbers(level, settings)["gl-largest"] * SOLDIER


def _spare(name: str, settings: Settings, levels: Mapping[str, str]) -> list[list[str]]:
    """Give for each level the facts before a kind on top."""
    one = [f"up-pending-objects c: {rome_id(name)} < 1"]
    if name in SECOND:
        one.append(f"building-type-count {rome_id(SECOND[name])} > 1")
    return [[*one, fact, f"food-amount >= {price(name, level, settings)}"] for level, fact in levels.items()]


def grow(rules: Rules, settings: Settings, levels: Mapping[str, str], player: int) -> None:
    """Write the rules of the steps. They stand in front of the rules that train."""
    if not settings.get("army"):
        return
    rules.constant("gl-step", STEP)
    later = [(place, name) for place, name in enumerate(kinds(settings), start=1) if name in _on_top(settings)]
    for place, _ in later:
        rules.constant(f"gl-wanted-{place}", WANTED + place)
    start = ["set-goal gl-step 0", *(f"set-goal gl-wanted-{place} 0" for place, _ in later), "disable-self"]
    rules.rule(["true"], start)
    _steps(rules, settings, levels, player)
    for number, step in enumerate(settings.get("army", []), start=1):
        reached = f"up-compare-goal gl-step c:>= {number}"
        for name, wanted in step.get("builds", {}).items():
            kind = rome_id(name)
            rules.rule(
                [reached, f"building-type-count-total {kind} < {wanted}", f"can-build {kind}"], [f"build {kind}"]
            )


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


def counted(kind: int, place: int) -> str:
    """Return the action that counts what he has of a kind, by the id of its first form alone.

    The game counts the whole line by each of its ids (F-0048). With each later form added, 3 Scout Ships counted as
    9, and no more were trained.
    """
    return f"up-get-fact unit-type-count-total {kind} gl-count-{place}"


def count(rules: Rules, settings: Settings) -> None:
    """Count each kind, and a newer kind with the older one too. This stands before the steps."""
    places = _places(settings)
    for name, place in places.items():
        rules.constant(f"gl-count-{place}", COUNTS + place)
        rules.rule(["true"], [counted(rome_id(name), place)])
    for new, (old, _) in _replaced(settings).items():
        if rome_id(new) not in later_forms(rome_id(old)):  # Of one line, the older id counts it already.
            rules.rule(["true"], [f"up-modify-goal gl-count-{places[old]} g:+ gl-count-{places[new]}"])


def train(
    rules: Rules, settings: Settings, ready: list[str], levels: Mapping[str, str], waits: Mapping[str, list[str]]
) -> None:
    """Write the rules that train, for an opponent whose army grows.

    `ready` holds what stands before every soldier, and `waits` what stands before one of a kind.
    """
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
        for spare in _spare(name, settings, levels) if name in _on_top(settings) else [[]]:
            rules.rule([*facts, *spare, f"can-train {kind}", *waits.get(name, [])], [f"train {kind}"])
