"""Gives the tests of one campaign its missions and their scripts."""

import re

from ror_missions import changes
from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name
from ror_missions.opponents import script_for
from ror_missions.originals import Original
from scenarios.library import Scenario


def rules_of(text: str) -> list[str]:
    """Return the rules of a script, one by one."""
    return text.split("(defrule")[1:]


def goal_values(text: str, goal: str) -> list[int]:
    """Return the numbers that a script gives a goal, in its order."""
    return [int(found[1]) for found in re.finditer(rf"set-goal {goal} (\d+)", text)]


class Campaign:
    def __init__(self, name: str) -> None:
        self.name: str = name
        self.missions: dict[str, Original] = {
            short_name(mission).removeprefix(f"{name}-"): load(mission)
            for mission in all_missions(KEPT)
            if short_name(mission).startswith(name)
        }
        self._ended: dict[str, Scenario] = {}

    def script(self, mission: str, number: int) -> str:
        return script_for(self.missions[mission], f"{self.name}-{mission}", number)

    def ended(self, mission: str) -> Scenario:
        """Give the mission as we convert it, with the triggers that end it. Every caller gets the same one."""
        if mission in self._ended:
            return self._ended[mission]
        name, original = f"{self.name}-{mission}", self.missions[mission]
        scenario, ids = laid_out(changes.on_top_of(original, name), name)
        _ = end(scenario, original, ids, name, Comfort())
        self._ended[mission] = scenario
        return scenario
