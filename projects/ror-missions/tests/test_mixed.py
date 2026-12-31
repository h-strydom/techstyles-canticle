"""A wave of a mixed army holds each kind, in every mission. A small stand-in for the game runs its rules."""

import operator
import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from typing import TypedDict, Unpack

import pytest
from mission_reading import rules as mission_rules

from ror_missions.bowmen import with_bowmen
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import LEVELS, script_for
from ror_missions.settings import Attack, Settings, all_settings, numbers, rome_id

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
    **dict.fromkeys(("Stone Thrower", "Catapult", "Heavy Catapult", "Ballista", "Helepolis"), "913"),
    "Priest": "918",
    "Scout": str(rome_id("Scout")),
}
BOARDERS = ["906", "900", "912", "936", "913"]  # Whom a transport takes.
DIFFICULTY = {"standard": 3, "moderate": 2, "hard": 1}  # What the game's fact `difficulty` reads.
COMPARE: dict[str, Callable[[int, int], bool]] = {
    "<=": operator.le,
    "==": operator.eq,
    ">=": operator.ge,
    ">": operator.gt,
}


@dataclass(frozen=True)
class Man:
    kind: str  # His class, and the id of a Scout, by which a search names him.
    ashore: bool = False
    boarding: bool = False  # In the group of a landing, which has its flag.


def _rules(text: str) -> list[tuple[list[str], list[str]]]:
    found: list[tuple[list[str], list[str]]] = []
    for part in mission_rules(text):
        facts, _, actions = part.partition("=>")
        lines = [re.findall(r"^\s*\((.*)\)\s*$", block, re.MULTILINE) for block in (facts, actions)]
        found.append((lines[0], lines[1]))
    return found


# What `up-modify-goal` does with the number of a goal and another number.
SUMS: dict[str, Callable[[int, int], int]] = {
    **{"=": lambda _, other: other, "+": operator.add, "-": operator.sub, "*": operator.mul},
    **{"/": lambda mine, other: mine // other, "min": min, "max": max},
}


class At(TypedDict, total=False):
    """Where a pick is made, for whoever may have throwers against a wall (siege.py)."""

    level: str
    seen: bool  # A wall was seen.


class _Script:
    """Stands in for the game while the rules run that pick a wave."""

    def __init__(self, home: list[Man], goals: dict[str, int]) -> None:
        self.home: list[Man] = home
        self.goals: dict[str, int] = goals
        self.taken: list[int] = []  # The list of our search, by places at home.
        self.wave: list[Man] = []

    def value(self, kind: str, name: str) -> int:
        return int(name) if kind == "c:" else self.goals[name]

    def holds(self, fact: str, level: str) -> bool:
        match fact.split():
            case ["true"]:
                return True
            case ["difficulty", how, number]:
                return COMPARE[how](DIFFICULTY[level], int(number))
            case ["up-compare-goal", name, how, number]:
                return COMPARE[how](self.goals[name], int(number))
            case _:
                raise AssertionError(fact)

    def search(self, word: list[str]) -> None:
        match word[0]:
            case "up-full-reset-search":
                self.taken = []
            case "up-find-local":
                limit = len(self.taken) + self.value(word[3], word[4])
                new = (at for at, man in enumerate(self.home) if man.kind == word[2] and at not in self.taken)
                self.taken = [*self.taken, *new][:limit]
            case "up-remove-objects" if word[2] == "-1":  # By the place in the list.
                del self.taken[self.value(word[3][:2], word[4]) :]
            case "up-remove-objects" if word[2] == "73":  # Whoever has the flag of the landing's group.
                self.taken = [at for at in self.taken if not self.home[at].boarding]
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


def _say_throwers(script: _Script, rules: list[tuple[list[str], list[str]]], level: str) -> None:
    """Run what says in front of the pick how many throwers go. The rules that deal the levels set more than that."""
    for facts, actions in rules:
        says = [each for each in actions if re.match(r"(set-goal|up-modify-goal) gl-siege(-top)? ", each)]
        if says and "disable-self" not in actions and all(script.holds(fact, level) for fact in facts):
            for action in says:
                script.run(action)


def _wave(text: str, home: list[Man], size: int, siege: int = 0, **at: Unpack[At]) -> list[Man]:
    """Run the rules that pick a wave, and give whom they take.

    `level` and `seen` count where throwers come to whoever has seen a wall (siege.py).
    """
    rules = _rules(text)
    (when,) = (facts for facts, actions in rules if "up-create-group 0 0 c: wave" in actions)
    script = _Script(home, {"gl-wave-size": size, "gl-siege": siege})
    if "gl-siege-top" in text:
        script.goals["gl-throwers"] = 2 if at.get("seen") else 0  # So many he keeps once a wall was seen.
        _say_throwers(script, rules, at.get("level", "hard"))
    # Who shoots is counted before the pick, in one rule or more: all from the full search to what reads it.
    always = [action for facts, actions in rules if facts == ["true"] for action in actions]
    reads = next((at for at, action in enumerate(always) if action.startswith("up-modify-goal gl-bows ")), None)
    if reads is not None:
        starts = max(at for at, action in enumerate(always[:reads]) if action == "up-full-reset-search")
        for action in [*always[starts : reads + 1], *(each for each in always if " gl-others " in f"{each} ")]:
            script.run(action)
    for action in (action for facts, actions in rules if facts == when for action in actions):
        script.run(action)
    return script.wave


def _army(mission: str, number: int, settings: Settings, level: str) -> list[Man]:
    """Give the soldiers of an opponent: those on the map, and as many as he trains."""
    there = [object_name(thing.kind) for thing in MISSIONS[mission].players[number - 1].objects]
    settings = with_bowmen(settings, MISSIONS[mission].players[number - 1])  # With those who shoot.
    wanted = numbers(level, settings)
    for place, name in enumerate(settings.get("trains", {}), start=1):
        there += [name] * wanted[f"gl-wanted-{place}"]
    return [Man(CLASSES[name]) for name in there if name in CLASSES]


def _attack(mission: str, number: int) -> Attack:
    return all_settings()[mission][str(number)].get("attack", {})


def _leaving(attack: Attack) -> set[str]:
    """Name the kinds that share a wave."""
    stays = {f"{name}-class" for name in attack.get("stays", [])}
    kinds = {"936", "912", "906", "900", "slinger-class"} - ({"slinger-class"} & stays)
    return kinds | ({"918"} if attack.get("takes_priests") else set())


def _mixes(mission: str, number: int) -> bool:
    attack = all_settings()[mission][str(number)].get("attack")
    if attack is None or "how" in attack or "nearest" in attack or "follows" in attack:
        return False
    home = _army(mission, number, all_settings()[mission][str(number)], "moderate")
    return len({man.kind for man in home} & _leaving(attack)) > 1


MIXED = [each for each in OPPONENTS if _mixes(*each)]


def test_some_opponents_have_a_mixed_army() -> None:
    assert ("ascent-of-egypt-7", 3) in MIXED
    assert ("reign-of-the-hittites-1", 2) in MIXED


@pytest.mark.parametrize(("mission", "number"), MIXED)
def test_a_wave_holds_each_kind_about_as_they_stand_at_home(mission: str, number: int) -> None:
    settings, attack = all_settings()[mission][str(number)], _attack(mission, number)
    text = script_for(MISSIONS[mission], mission, number)
    for level in LEVELS:
        home = _army(mission, number, settings, level)
        at_home = Counter(man.kind for man in home)
        kinds = {kind: many for kind, many in at_home.items() if kind in _leaving(attack)}
        values = numbers(level, settings)
        scouts = at_home[CLASSES["Scout"]] if attack.get("takes_scouts") else 0
        for siege in {values["gl-siege"], values.get("gl-siege-later", values["gl-siege"])}:
            first = min(siege, at_home["913"]) + scouts
            for size in {values["gl-wave-size"], values["gl-largest"]}:
                wave = Counter(man.kind for man in _wave(text, home, size, siege, level=level))
                assert set(wave) <= set(kinds) | {"913", CLASSES["Scout"]}
                shoots = any(at_home[kind] for kind in ("900", "936", "slinger-class"))  # One has a place for sure.
                assert wave["913"] == min(siege, at_home["913"], size - shoots)
                _shares(wave, kinds, size, first, level)
        if "gl-siege-top" in text:
            _takes_throwers(text, home, kinds, values, level)


def _shares(wave: Counter[str], kinds: dict[str, int], size: int, first: int, level: str) -> None:
    """Check that the wave is full, and that the kinds share what is left beside those who are sure of a place."""
    assert wave.total() == min(size, first + sum(kinds.values()))
    if size - first < len(kinds):
        return
    assert set(kinds) <= set(wave), (level, size, kinds, dict(wave))
    rest, beyond = min(size - first, sum(kinds.values())) - len(kinds), sum(kinds.values()) - len(kinds)
    for kind, many in kinds.items():
        share = 1 + rest * (many - 1) / max(beyond, 1)
        assert abs(wave[kind] - share) < 2, (level, size, kinds, dict(wave))


def _takes_throwers(text: str, home: list[Man], kinds: dict[str, int], values: dict[str, int], level: str) -> None:
    """With two throwers at home: nothing changes before a wall was seen. After it, they come on top on Hard, so
    that it is no weaker, and below Hard take places, at most one for each three men.
    """
    armed = [*home, Man("913"), Man("913")]
    for size in {3, 4, 7, 8, values["gl-wave-size"], values["gl-largest"]}:
        before = Counter(man.kind for man in _wave(text, home, size, level=level))
        assert Counter(man.kind for man in _wave(text, armed, size, level=level)) == before
        after = Counter(man.kind for man in _wave(text, armed, size, level=level, seen=True))
        if level == "hard":
            assert after == before + Counter({"913": 2}), (level, size)
            continue
        throwers = 0 if size < 4 else 1 if size < 8 else 2
        assert after["913"] == throwers, (level, size)
        _shares(after, kinds, size, throwers + before[CLASSES["Scout"]], level)


LANDERS = [
    (mission, number)
    for mission, number in OPPONENTS
    if "landing" in all_settings()[mission][str(number)]
    and "attack" in all_settings()[mission][str(number)]
    and _attack(mission, number).get("how") != "ships"
]


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_a_wave_leaves_those_who_board_and_those_who_are_ashore(mission: str, number: int) -> None:
    text = script_for(MISSIONS[mission], mission, number)
    stay = [Man(kind, boarding=True) for kind in BOARDERS] + [Man(kind, ashore=True) for kind in BOARDERS]
    there = [Man(kind) for kind in BOARDERS] * 3
    wave = _wave(text, [*stay, *there], 200, siege=200, seen=True)
    assert not [man for man in wave if man.boarding or man.ashore]
    assert wave
    # The flag is set when they are told to board. No wave is picked in the one pass between the pick of the
    # passengers and their flag.
    set_at, taken_off = text.index("(up-modify-group-flag 1 c: landing)"), text.index("(up-modify-group-flag 0 c: ")
    assert set_at < text.index("(up-create-group 0 0 c: wave)")
    assert "(goal gl-landing-step 3)" in text[set_at:taken_off]
    (when,) = (facts for facts, actions in _rules(text) if "up-create-group 0 0 c: wave" in actions)
    assert "up-compare-goal gl-landing-step != 2" in when


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_whoever_boards_is_kept_back_until_the_ship_has_unloaded(mission: str, number: int) -> None:
    """The flag comes off at the end of step 4, by the clock alone, so that a sunk ship takes it off as well."""
    text = script_for(MISSIONS[mission], mission, number)
    ((facts, actions),) = (
        (facts, actions)
        for facts, actions in _rules(text)
        if "up-modify-group-flag 0 c: landing" in str(actions) and "goal gl-landing-step 3" not in facts  # loading.py
    )
    assert "goal gl-landing-step 4" in facts
    assert "up-compare-goal gl-time g:>= gl-landing-at" in facts
    assert "set-goal gl-landing-step 0" in actions
    assert not [fact for fact in facts if "ship" in fact or "search" in fact or "group" in fact]


def test_some_opponents_land_and_attack_on_foot() -> None:
    assert LANDERS


def test_the_slingers_of_babylon_stay_with_its_farms() -> None:
    mission, number = "reign-of-the-hittites-2", 3
    text = script_for(MISSIONS[mission], mission, number)
    home = [*[Man("913")] * 2, *[Man("912")] * 6, *[Man("slinger-class")] * 3]
    wave = Counter(man.kind for man in _wave(text, home, 3, siege=1))
    assert wave == {"912": 2, "913": 1}


def _ready(text: str, home: list[Man]) -> int:
    """Run the rules that count who can leave, and give their number."""
    script = _Script(home, {"gl-siege": 2, "gl-watch-lack": 0})
    for facts, actions in _rules(text) * 2:  # Who stands guard is counted after who may leave.
        counts = any(word in line for line in actions for word in ("gl-ready", "up-find-local", "gl-watch-lack"))
        if facts == ["true"] and counts:
            for action in actions:  # Nobody carries the mark of a guard yet, so a search for those finds none.
                script.run("up-full-reset-search" if "g:!= gl-guard-mark" in action else action)
    return script.goals["gl-ready"]


@pytest.mark.parametrize("slingers", [0, 1, 2, 3])
def test_babylon_never_leaves_its_farms_without_a_guard(slingers: int) -> None:
    """Who stays is 2, less the Slingers at home: cavalry or a thrower stands in for each one that is missing."""
    mission, number = "reign-of-the-hittites-2", 3
    text = script_for(MISSIONS[mission], mission, number)
    home = [*[Man("913")] * 2, *[Man("912")] * 6, *[Man("slinger-class")] * slingers]
    ready = _ready(text, home)
    wave = _wave(text, home, ready, siege=2)
    assert len(home) - slingers - len(wave) == max(2 - slingers, 0)


def test_the_sumerians_send_a_single_man_first_who_shoots() -> None:
    """Their sheet says one Axeman. Every wave brings one who shoots, and that goes before (bowmen.py)."""
    mission, number = "voices-of-babylon-1", 2
    text = script_for(MISSIONS[mission], mission, number)
    home = [Man("936"), Man("912"), Man("906"), Man("906")]
    assert [man.kind for man in _wave(text, home, 1)] == ["936"]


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
