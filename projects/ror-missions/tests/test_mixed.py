"""A wave of a mixed army holds each kind, in every mission. A small stand-in for the game runs its rules."""

import operator
import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass

import pytest

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import LEVELS, script_for
from ror_missions.settings import Settings, all_settings, numbers

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
OPPONENTS = [(name, int(number)) for name, players in all_settings().items() for number in players]
# The classes of the game's data, as our scripts write them, by the names of the original.
CLASSES = {
    **dict.fromkeys(("Clubman", "Axeman", "Short Swordsman", "Broad Swordsman", "Long Swordsman"), "906"),
    **dict.fromkeys(("Hoplite", "Phalanx", "Legion", "Centurion"), "906"),
    **dict.fromkeys(("Bowman", "Improved Bowman", "Composite Bowman"), "900"),
    **dict.fromkeys(("Chariot Archer", "Horse Archer", "Elephant Archer", "Heavy Horse Archer"), "936"),
    **dict.fromkeys(("Chariot", "Scythe Chariot", "Cavalry", "Heavy Cavalry", "Cataphract"), "912"),
    **dict.fromkeys(("War Elephant", "Armored Elephant", "Camel Rider"), "912"),
    "Slinger": "slinger-class",
}


@dataclass(frozen=True)
class Man:
    kind: str  # His class.
    ashore: bool = False


def _rules(text: str) -> list[tuple[list[str], list[str]]]:
    found: list[tuple[list[str], list[str]]] = []
    for part in text.split("(defrule")[1:]:
        facts, _, actions = part.partition("=>")
        lines = [re.findall(r"^\s*\((.*)\)\s*$", block, re.MULTILINE) for block in (facts, actions)]
        found.append((lines[0], lines[1]))
    return found


# What `up-modify-goal` does with the number of a goal and another number.
SUMS: dict[str, Callable[[int, int], int]] = {
    **{"=": lambda _, other: other, "+": operator.add, "-": operator.sub, "*": operator.mul},
    **{"/": lambda mine, other: mine // other, "min": min, "max": max},
}


class _Script:
    """Stands in for the game while the rules run that pick a wave."""

    def __init__(self, home: list[Man], goals: dict[str, int]) -> None:
        self.home: list[Man] = home
        self.goals: dict[str, int] = goals
        self.taken: list[int] = []  # The list of our search, by places at home.
        self.wave: list[Man] = []

    def value(self, kind: str, name: str) -> int:
        return int(name) if kind == "c:" else self.goals[name]

    def search(self, word: list[str]) -> None:
        match word[0]:
            case "up-full-reset-search":
                self.taken = []
            case "up-find-local":
                limit = len(self.taken) + self.value(word[3], word[4])
                new = (at for at, man in enumerate(self.home) if man.kind == word[2] and at not in self.taken)
                self.taken = [*self.taken, *new][:limit]
            case "up-remove-objects" if word[2] == "-1":  # By the place in the list.
                del self.taken[self.value("g:", word[4]) :]
            case "up-remove-objects" if word[2] == "44":  # Whoever is near a beach.
                self.taken = [at for at in self.taken if not self.home[at].ashore]
            case _:
                pass

    def run(self, action: str) -> None:
        word = action.split()
        match word[0]:
            case "up-get-search-state":
                self.goals[word[1]] = len(self.taken)
            case "set-goal":
                self.goals[word[1]] = int(word[2])
            case "up-modify-goal":
                kind, operation = word[2].split(":")
                other = self.value(f"{kind}:", word[3])
                self.goals[word[1]] = SUMS[operation](self.goals.get(word[1], 0), other)
            case "up-create-group":
                self.wave = [self.home[at] for at in self.taken]
            case _:
                self.search(word)


def _wave(text: str, home: list[Man], size: int, siege: int = 0) -> list[Man]:
    """Run the rules that pick a wave, and give whom they take."""
    rules = _rules(text)
    (when,) = (facts for facts, actions in rules if "up-create-group 0 0 c: wave" in actions)
    script = _Script(home, {"gl-wave-size": size, "gl-siege": siege})
    for action in (action for facts, actions in rules if facts == when for action in actions):
        script.run(action)
    return script.wave


def _army(mission: str, number: int, settings: Settings, level: str) -> list[Man]:
    """Give the soldiers of an opponent: those on the map, and as many as he trains."""
    there = [object_name(thing.kind) for thing in MISSIONS[mission].players[number - 1].objects]
    wanted = numbers(level, settings)
    for place, name in enumerate(settings.get("trains", {}), start=1):
        there += [name] * wanted[f"gl-wanted-{place}"]
    return [Man(CLASSES[name]) for name in there if name in CLASSES]


def _mixes(mission: str, number: int) -> bool:
    attack = all_settings()[mission][str(number)].get("attack")
    if attack is None or "how" in attack or "nearest" in attack or "follows" in attack:
        return False
    return len({man.kind for man in _army(mission, number, all_settings()[mission][str(number)], "moderate")}) > 1


MIXED = [each for each in OPPONENTS if _mixes(*each)]


def test_some_opponents_have_a_mixed_army() -> None:
    assert ("ascent-of-egypt-7", 3) in MIXED
    assert ("reign-of-the-hittites-1", 2) in MIXED


@pytest.mark.parametrize(("mission", "number"), MIXED)
def test_a_wave_holds_each_kind_about_as_they_stand_at_home(mission: str, number: int) -> None:
    settings = all_settings()[mission][str(number)]
    text = script_for(MISSIONS[mission], mission, number)
    for level in LEVELS:
        home = _army(mission, number, settings, level)
        kinds = Counter(man.kind for man in home)
        values = numbers(level, settings)
        for size in {values["gl-wave-size"], values["gl-largest"]}:
            wave = Counter(man.kind for man in _wave(text, home, size))
            assert wave.total() == min(size, len(home))
            if size < len(kinds):
                continue
            assert set(wave) == set(kinds)
            rest, beyond = wave.total() - len(kinds), len(home) - len(kinds)
            for kind, many in kinds.items():
                share = 1 + rest * (many - 1) / max(beyond, 1)
                assert abs(wave[kind] - share) < 2, (level, size, dict(kinds), dict(wave))


def _any_mixed() -> tuple[str, Settings]:
    mission, number = "reign-of-the-hittites-1", 2
    return script_for(MISSIONS[mission], mission, number), all_settings()[mission][str(number)]


def test_siege_keeps_its_number_and_whoever_is_ashore_stays() -> None:
    mission, number = "reign-of-the-hittites-3", 3
    text = script_for(MISSIONS[mission], mission, number)
    home = [*[Man("913")] * 4, *[Man("906")] * 8, *[Man("900")] * 4]
    wave = Counter(man.kind for man in _wave(text, home, 8, siege=2))
    assert wave.total() == 8
    assert wave["913"] == 2
    assert wave["906"] in {3, 4}  # 2 in 3 of the 6 places, as the division may round.
    assert wave["900"] == 6 - wave["906"]


def test_a_small_wave_is_never_larger_than_its_size() -> None:
    text, _ = _any_mixed()
    home = [Man("936"), Man("912"), Man("906"), Man("900"), Man("slinger-class")]
    for size in range(1, 6):
        assert len(_wave(text, home, size)) == size


def test_one_kind_alone_fills_the_wave() -> None:
    text, _ = _any_mixed()
    assert len(_wave(text, [Man("900")] * 9, 7)) == 7
