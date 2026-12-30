"""The AI scripts of our own. No script of another game or person is here."""

import re
from dataclasses import dataclass, field
from importlib.resources import files

WITH_FLEEING = ("workers",)  # The test of the suite uses the part that the missions use.
# Return of Rome does not know every name of the public list
# (https://airef.github.io/parameters/parameters-details.html). It refused `object-data-distance` and `status-resource`,
# and a script with one unknown word does not run at all. So the commands that begin with `up-` get the numbers of that
# list. In our files the names stay, because people read them.
NUMBERS = {
    **{"object-data-index": -1, "object-data-type": 1, "object-data-hitpoints": 10, "object-data-distance": 44},
    **{"object-data-player": 20, "object-data-id": 0},
    **{"object-data-class": 2, "object-data-action": 5, "object-data-group-flag": 73},
    **{"status-ready": 2, "status-resource": 3, "list-active": 0, "timer-running": 2, "research-available": 1},
    **{"search-local": 1, "search-remote": 2, "search-order-asc": 1},
    "farm-class": 949,
    **{"position-self": 9, "position-object": 12, "place-point": 3},
    **{
        "action-default": 0,
        "action-move": 1,
        "action-garrison": 7,
        "action-unload": 9,
        "action-gather": 11,
        "action-attack-move": 19,
    },
    **{"archery-class": 900, "building-class": 903, "villager-class": 904, "infantry-class": 906},
    **{"cavalry-class": 912, "siege-weapon-class": 913, "monastery-class": 918, "wall-class": 927},
    **{"cavalry-archer-class": 936, "gate-class": 939, "tower-class": 952},
    **{"trade-boat-class": 902, "transport-ship-class": 920, "fishing-ship-class": 921, "warship-class": 922},
}


def in_numbers(text: str) -> str:
    """Write the numbers of the names into every command that begins with `up-`."""

    def command(found: re.Match[str]) -> str:
        return " ".join(str(NUMBERS.get(word, word)) for word in found[0].split(" "))

    return re.sub(r"(?<=\()up-[^()\n]+", command, text)


def script(name: str) -> str:
    text = files("ror_missions").joinpath("scripts", f"{name}.per").read_text(encoding="utf-8")
    return in_numbers(f"{text}\n{script('general/flee')}" if name in WITH_FLEEING else text)


@dataclass
class Rules:
    """Rules of a script that Python writes, because a mission or a level decides about them."""

    lines: list[str] = field(default_factory=list)

    def rule(self, facts: list[str], actions: list[str]) -> None:
        self.lines += ["", "(defrule", *(f"    ({fact})" for fact in facts), "=>"]
        self.lines += [*(f"    ({action})" for action in actions), ")"]

    def constant(self, name: str, value: int) -> None:
        self.lines.append(f"(defconst {name} {value})")
