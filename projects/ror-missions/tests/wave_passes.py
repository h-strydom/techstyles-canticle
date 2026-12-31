"""Plays the passes of a whole script for what one wave after the other leaves in a goal (4367).

Only the rules that set `gl-left` or that goal run, in the order of the script. A fact that is not about goals, the
size of the wave or a timer never holds. The pick of a wave is not asked: the test says in which pass it happens.
"""

import re
from typing import cast

from mission_reading import MISSIONS
from rule_facts import COMPARE, of_goals, sides

from ror_missions.kept import load
from ror_missions.opponents import script_for

PICK = "set-goal gl-left 2"


class Passes:
    constants: dict[str, int]
    goals: dict[str, int]
    sent_home: bool
    rules: list[tuple[list[str], list[str]]]

    def __init__(self, mission: str, number: int, goal: str, **goals: int) -> None:
        text = script_for(load(MISSIONS[mission]), mission, number)
        text = "\n".join(line.partition(";")[0] for line in text.splitlines())
        found = cast("list[tuple[str, str]]", re.findall(r"\(defconst (\S+) (-?\d+)\)", text))
        self.constants = {name: int(value) for name, value in found}
        self.goals = {"gl-left": 0, goal: 0, **{name.replace("_", "-"): value for name, value in goals.items()}}
        self.sent_home = False
        self.rules = []
        touches = re.compile(rf"(set-goal|up-modify-goal) (gl-left|{goal}) ")
        for rule in text.split("(defrule")[1:]:
            facts, actions = sides(rule)
            if "disable-self" not in actions and any(map(touches.match, actions)):
                self.rules.append((facts, actions))

    def _value(self, word: str) -> int:
        if word.startswith("gl-"):
            return self.goals.get(word, 0)
        return self.constants[word] if word in self.constants else int(word)

    def _holds(self, fact: str) -> bool:
        words = fact.split()
        if (held := of_goals(words, self._value)) is not None:
            return held
        match words:
            case ["timer-triggered", _]:
                return True
            case ["up-group-size", "c:", "wave", how, size]:
                return COMPARE[how](1, int(size))
            case _:
                return False

    def run(self, *, picks: bool = False) -> None:
        for facts, actions in self.rules:
            if PICK in actions:
                if picks:
                    self.goals["gl-left"] = 2
                continue
            if not all(map(self._holds, facts)):
                continue
            for action in actions:
                match action.split():
                    case ["set-goal", name, value]:
                        self.goals[name] = self._value(value)
                    case ["up-modify-goal", name, "c:+", value]:
                        self.goals[name] = self._value(name) + self._value(value)
                    case ["up-reset-group", *_]:
                        self.sent_home = True
                    case _:
                        pass
