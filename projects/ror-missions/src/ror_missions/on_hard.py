"""Gives a town on Hard an age that the lower levels do not have, and what comes with it (#4353).

Every rule asks for Hard, so Easy and Moderate play as without it. The age waits for no one: it is paid when the food
lies there, which is when the town has its villagers and soldiers. The new soldiers come on top, and only while all
kinds of before are complete, so that no wave loses one for them.
"""

from ror_missions.our_scripts import Rules, in_numbers
from ror_missions.placement import clearing
from ror_missions.settings import RESEARCHES, Settings, rome_id

HARD = "difficulty <= 1"
DONE = 3  # The status of a research that is complete.


def on_hard(settings: Settings, before: str) -> str:
    """Return the rules that stand behind the script `before`, or nothing for who has none."""
    plan = settings.get("on_hard", {})
    if not plan:
        return ""
    rules = Rules()
    reached: list[str] = []
    for age in plan.get("ages", []):
        rules.rule([HARD, f"can-research {RESEARCHES[age]}"], [f"research {RESEARCHES[age]}"])
        reached.append(f"up-research-status c: {RESEARCHES[age]} >= {DONE}")
    for name in plan.get("researches", []):
        rules.rule([HARD, *reached, f"can-research {RESEARCHES[name]}"], [f"research {RESEARCHES[name]}"])
    for name, number in plan.get("builds", {}).items():
        kind = rome_id(name)
        due = [HARD, *reached, f"building-type-count-total {kind} < {number}", f"can-build {kind}"]
        rules.rule(due, [f"build {kind}"])
    places = range(1, len(settings.get("trains", {})) + 1)
    complete = [f"up-compare-goal gl-count-{place} g:>= gl-wanted-{place}" for place in places]
    for name, number in plan.get("trains", {}).items():
        kind = rome_id(name)
        due = [HARD, *reached, *complete, f"unit-type-count-total {kind} < {number}", f"can-train {kind}"]
        rules.rule(due, [f"train {kind}"])
    text = in_numbers("\n".join(rules.lines).strip("\n"))
    return f"{text}\n{clearing(text, before=before, only=[HARD])}".strip("\n")
