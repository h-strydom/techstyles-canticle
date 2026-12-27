"""Makes the army of an opponent better as the mission goes on, in the steps that his settings name under `army`.

From the minute of a step on he researches its technologies, trains its kinds beside the old ones, and wants as many of
each as the step says, 0 for none. Upgrades turn who stands into the better form, so a later wave is made of them. The
minutes and numbers follow the level by the general table, as all others do.

An age comes before upgrades: from a little before its minute, and as long as he can begin it and has not, he researches
none, and trains nobody beyond the next wave.
"""

from collections.abc import Mapping

from ror_missions.our_scripts import Rules
from ror_missions.settings import MINUTE, PRESSURE, SHARES, Settings, Step, numbers, rome_id

# The goals of this part.
STEP, AGING, AGE_DUE = 170, 171, 172
WANTED = 173  # One number for each kind from here on, that no earlier step knows.
AHEAD = 3 * MINUTE  # So long before an age is due he begins to keep for it.
ACTIONS = 16  # So many of a step go into one rule.


def kinds(settings: Settings) -> list[str]:
    """Name all kinds that he trains, those of the start first."""
    found = dict.fromkeys(settings.get("trains", {}))
    for step in settings.get("army", []):
        found |= dict.fromkeys(step.get("trains", {}))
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
    if "attack" in settings:
        rules.rule(["goal gl-aging 1", "up-compare-goal gl-ready g:>= gl-wave-size"], ["set-goal gl-holding 1"])


def grow(rules: Rules, settings: Settings, levels: Mapping[str, str], researches: Mapping[str, int]) -> None:
    """Write the rules of the steps. They stand in front of the rules that train."""
    if not settings.get("army"):
        return
    for name, value in {"gl-step": STEP, "gl-aging": AGING, "gl-age-due": AGE_DUE}.items():
        rules.constant(name, value)
    later = list(enumerate(kinds(settings), start=1))[len(settings.get("trains", {})) :]
    for place, _ in later:
        rules.constant(f"gl-wanted-{place}", WANTED + place)
    start = ["set-goal gl-step 0", *(f"set-goal gl-wanted-{place} 0" for place, _ in later), "disable-self"]
    rules.rule(["true"], start)
    _steps(rules, settings, levels)
    _age(rules, settings, levels, researches)
    for number, step in enumerate(settings.get("army", []), start=1):
        reached = f"up-compare-goal gl-step c:>= {number}"
        for name, count in step.get("builds", {}).items():
            kind = rome_id(name)
            rules.rule([reached, f"building-type-count-total {kind} < {count}", f"can-build {kind}"], [f"build {kind}"])
        for name in step.get("researches", []):
            research = researches[name]
            rules.rule(["goal gl-aging 0", reached, f"can-research {research}"], [f"research {research}"])
