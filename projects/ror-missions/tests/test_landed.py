"""A man who was set ashore and has nothing left to do goes for what is left of you.

Seen in I Shall Return on Hard on 2026-12-28: once your Town Center had fallen, three or four Bowmen who had landed
stood still, while two of your people lived 10 to 20 tiles away. A first rework of this sent everybody who stands still
on a round, also a Stone Thrower who shoots from where he stands, so the order of the landing itself stays as it was.
"""

import math
import re
from dataclasses import dataclass
from typing import final

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.landing import _into  # pyright: ignore[reportPrivateUsage] the guard itself is under test
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

SOGA = "yamato-6"
BOWMAN, VILLAGER, BUILDING, THROWER = "900", "904", "903", "913"  # The classes of the game.
IDLE, BUSY = -1, 600  # What `object-data-action` says.
FLAGS = {"wave": 1, "landing": 2, "landed": 4, "errand": 5}  # The numbers of the groups.
UNFLAGGED = -2  # Never marked, and the mark taken off again reads so too (tries.md, row 45).
GOAL, BY_THE_BEACH, HARBOUR = (77, 87), (66, 86), (45, 52)  # Only the second is so near to the beach as ashore.
LANDED, ERRAND = FLAGS["landed"], FLAGS["errand"]
type Place = tuple[int, int]

LANDINGS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if "landing" in his
]


def _script(mission: str = SOGA, number: int = 2) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _parts(text: str) -> list[tuple[list[str], str]]:
    """Give the facts and the actions of each rule."""
    parts = (rule.partition("=>") for rule in rules(text))
    return [
        (re.findall(r"^\s*\((.*)\)\s*$", facts, re.MULTILINE), actions.partition("(defconst")[0])
        for facts, _, actions in parts
    ]


@dataclass(eq=False)
class Man:
    at: Place
    flag: int = LANDED
    action: int = IDLE
    kind: str = BOWMAN


@final
class Shore:
    """The rules of those who are ashore, run on soldiers of the computer player."""

    def __init__(self, *men: Man, mission: str = SOGA, number: int = 2) -> None:
        self.men = list(men)
        self.own = number  # Every man here is still his (turned.py).
        self.yours: dict[str, list[Place]] = {}  # What he sees of yours, by kind.
        self.goals: dict[str, int] = {}
        self.groups: dict[str, list[Man]] = {}
        self.local: list[Man] = []
        self.remote: list[Place] = []
        self.aimed = "1"
        self.within = 999
        self.target = (0, 0)
        self.sent: list[tuple[list[Man], Place]] = []
        self.attacked: list[tuple[list[Man], Place]] = []
        text = _script(mission, number)
        found = re.finditer(r"\(defconst ([\w-]+) (\d+)\)", text)
        self.constants = {str(each[1]): int(each[2]) for each in found}
        parts = _parts(text)
        words = ("errand", "landed", "thrower", "gl-ashore > 0")
        self.rules = [
            (facts, actions)
            for facts, actions in parts
            if any(word in " ".join(facts) + actions for word in words)
            and "disable-self" not in actions
            and "up-create-group 0 0 c: landing)" not in actions
            and "gl-picking" not in actions
            and "c: wave)" not in actions + " ".join(facts)
            and "gl-shore-x" not in actions
            and "action-move -1 -1" not in actions
            and "c: 922" not in actions
            and "ship-in-the-way" not in actions
        ]
        for facts, actions in parts:  # What holds from the start.
            if (
                facts == ["true"]
                and "disable-self" in actions
                and re.search(r"gl-(inland|beach|errand|ashore|round)", actions)
            ):
                self._act(actions)
        self.goals["gl-ashore"] = 40

    def turn(self) -> dict[int, list[Place]]:
        """Run one turn of the timer and the passes after it. Give where each man was sent, in order."""
        self.sent, self.attacked = [], []
        self.goals["gl-time"] = self.goals.get("gl-time", 0) + 20
        for timer in (True, *[False] * 6):
            for facts, actions in self.rules:
                if all(self._holds(fact, timer=timer) for fact in facts):
                    self._act(actions)
        return {place: [there for men, there in self.sent if man in men] for place, man in enumerate(self.men)}

    def _value(self, word: str) -> int:
        if word.lstrip("-").isdigit():
            return int(word)
        return self.goals.get(word, 0 if word.startswith("gl-") else self.constants[word])

    def _point(self, name: str) -> Place:
        return self._value(name), self._value(name.removesuffix("-x") + "-y")

    def _keep(self, name: str, place: Place) -> None:
        self.goals[name], self.goals[name.removesuffix("-x") + "-y"] = place

    def _holds(self, fact: str, *, timer: bool) -> bool:
        match fact.split():
            case ["true"]:
                return True
            case ["timer-triggered", _] | ["or", "(timer-triggered", *_]:
                return timer
            case ["goal", name, value]:
                return self._value(name) == int(value)
            case ["up-compare-goal", name, how, value]:
                left, right = self._value(name), self._value(value)
                return {"<": left < right, ">": left > right, ">=": left >= right}[how.partition(":")[2] or how]
            case ["up-group-size", "c:", group, ">", "0"]:
                return bool(self.groups.get(group))
            case ["up-set-target-object", search, "c:", _]:
                self.aimed = search
                return bool(self.local if search == "1" else self.remote)
            case _:
                raise AssertionError(fact)

    def _act(self, actions: str) -> None:
        for line in re.finditer(r"\(([^()]*)\)", actions):
            words = str(line[1]).split()
            if words[0] in {"disable-self", "enable-timer"}:
                continue
            if words[0] == "set-goal":
                self.goals[words[1]] = self._value(words[2])
            elif words[0] == "up-modify-goal":
                old, new = self._value(words[1]), self._value(words[3])
                how = words[2].partition(":")[2]
                self.goals[words[1]] = {"=": new, "+": old + new, "-": old - new, "mod": old % max(new, 1)}[how]
            elif words[0] in {"up-get-point", "up-set-target-point", "up-get-search-state"}:
                self._place(words)
            else:
                self._search(words)

    def _place(self, words: list[str]) -> None:
        match words:
            case ["up-get-point", "12", name]:
                self._keep(name, self.local[0].at if self.aimed == "1" else self.remote[0])
            case ["up-set-target-point", name]:
                self.target = self._point(name)
            case ["up-get-search-state", "gl-found"]:
                self.goals["gl-found"], self.goals["gl-found-others"] = len(self.local), len(self.remote)
            case _:
                raise AssertionError(words)

    def _search(self, words: list[str]) -> None:
        match words:
            case ["up-full-reset-search"]:
                self.local, self.remote, self.within = [], [], 999
            case ["up-reset-search", "0", "0", "1", "1"]:
                self.remote, self.within = [], 999
            case ["up-filter-distance", "c:", "-1", "c:", far]:
                self.within = self._value(far)
            case ["up-set-group", "1", "c:", group]:
                self.local = list(self.groups.get(group, []))
            case ["up-create-group", _, _, "c:", group]:
                self.groups[group] = list(self.local)
            case ["up-modify-group-flag", on, "c:", group]:
                for man in self.groups.get(group, []):
                    man.flag = FLAGS[group] if on == "1" else UNFLAGGED
            case ["up-remove-objects", "1", data, how, value]:
                self.local = [man for man in self.local if not self._meets(man, data, how, value)]  # All places first.
            case ["up-remove-objects", "2", "44", "<", far]:
                self.remote = [each for each in self.remote if math.dist(each, self.target) >= int(far)]
            case _:
                self._find(words)

    def _find(self, words: list[str]) -> None:
        match words:
            case ["up-find-local", "c:", kind, *_]:
                self.local += [
                    man for man in self.men if man.kind == kind and math.dist(man.at, self.target) <= self.within
                ]
            case ["up-find-remote", "c:", kind, *_]:
                seen = self.yours.get(kind, [])
                self.remote += [each for each in seen if math.dist(each, self.target) <= self.within]
            case ["up-clean-search", "1", "44", _]:  # The transport. No ship stands on this shore.
                pass
            case ["up-clean-search", "2", "44", _]:
                self.remote.sort(key=lambda each: math.dist(each, self.target))
            case ["up-target-objects", *_]:
                self.attacked.append((list(self.local), self.remote[0]))
            case ["up-reset-search", "1", "0", "0", "0"]:  # Only where the next search begins.
                pass
            case ["up-target-point", name, "19", *_]:
                self.sent.append((list(self.local), self._point(name)))
            case _:
                raise AssertionError(words)

    def _meets(self, man: Man, data: str, how: str, value: str) -> bool:
        place = self.local.index(man)
        have = {
            "20": self.own,
            "73": man.flag,
            "5": man.action,
            "44": int(math.dist(man.at, self.target)),
            "-1": place,
        }[data]
        want = FLAGS[value] if value in FLAGS else self._value(value)
        kind = how.partition(":")[2] or how
        return {"==": have == want, "!=": have != want, ">": have > want, "<": have < want, "<=": have <= want}[kind]


def test_a_shooter_who_stands_10_tiles_from_what_he_shoots_is_left_alone() -> None:
    shore = Shore(Man((70, 87), action=BUSY))
    shore.yours = {BUILDING: [(80, 87)], VILLAGER: [(90, 70)]}
    assert shore.turn() == {0: [GOAL]}  # The order of the landing, as ever, and no other.


def test_a_man_in_a_fight_is_left_alone() -> None:
    shore = Shore(Man(BY_THE_BEACH, action=BUSY))
    shore.yours = {VILLAGER: [(90, 70)]}
    assert shore.turn() == {0: [GOAL]}


def test_a_thrower_that_reads_as_idle_with_something_of_yours_in_reach_is_left_alone() -> None:
    """Between two shots it may read as doing nothing."""
    shore = Shore(Man(BY_THE_BEACH, kind=THROWER))
    shore.yours = {BUILDING: [(70, 86)], VILLAGER: [(90, 70)]}
    assert shore.turn() == {0: [GOAL]}


def test_an_idle_one_goes_for_your_people_and_is_not_called_back() -> None:
    man = Man(GOAL)
    shore = Shore(man)
    shore.yours = {VILLAGER: [(90, 70)]}
    assert shore.turn()[0][-1] == (90, 70)
    man.action = BUSY  # He walks, and fights on the way.
    assert shore.turn() == {0: []}


def test_who_has_arrived_and_stands_again_goes_on_to_the_next() -> None:
    man = Man(GOAL)
    shore = Shore(man)
    shore.yours = {VILLAGER: [(90, 70)]}
    _ = shore.turn()
    man.at, shore.yours = (90, 70), {VILLAGER: [(60, 90)]}
    assert shore.turn()[0][-1] == (60, 90)
    man.at, shore.yours = (60, 90), {}
    assert shore.turn()[0][-1] == GOAL  # Nothing is left: back to the goal of the landing.


def test_what_lies_across_the_water_does_not_make_him_swing() -> None:
    man = Man(GOAL)
    shore = Shore(man)
    shore.yours = {BUILDING: [(62, 23)]}  # Your first town, on his own side of the river.
    for _ in range(3):
        sent = shore.turn()[0]
        assert sent  # He looks around on his side.
        assert all(math.dist(place, GOAL) <= 30 for place in sent)
        man.at = sent[-1]


def test_one_who_was_sent_before_goes_on_to_who_stands_10_tiles_away() -> None:
    """With the mark of an errand the order of the landing leaves him, so he would stand for good."""
    shore = Shore(Man(GOAL, flag=ERRAND))
    shore.yours = {VILLAGER: [(87, 87)]}
    assert shore.turn() == {0: [(87, 87)]}


def test_one_who_stands_near_something_holds_nobody_back() -> None:
    near, far = Man((78, 87), flag=ERRAND), Man((60, 90), flag=ERRAND)
    shore = Shore(near, far)
    shore.yours = {BUILDING: [(80, 87)]}
    assert shore.turn() == {0: [(80, 87)], 1: [(80, 87)]}


def test_each_thrower_is_looked_at_by_itself() -> None:
    busy_place, free = Man((78, 87), flag=ERRAND, kind=THROWER), Man((60, 90), flag=ERRAND, kind=THROWER)
    shore = Shore(busy_place, free)
    shore.yours = {BUILDING: [(80, 87)]}
    sent = [shore.turn() for _ in range(2)]
    assert [turn[0] for turn in sent] == [[], []]  # It has a building in reach.
    assert [(80, 87)] in [turn[1] for turn in sent]


def test_a_thrower_in_reach_of_nothing_on_its_land_is_sent() -> None:
    shore = Shore(Man((53, 60), flag=ERRAND, kind=THROWER))
    shore.yours = {VILLAGER: [(51, 53)], BUILDING: [(90, 90)]}  # The villager is over the river, 7 tiles away.
    assert shore.turn() == {0: [(90, 90)]}


def test_one_who_is_over_the_water_without_a_mark_gets_one_and_is_sent() -> None:
    """Only a ship brings anybody there. Whoever the end of a voyage missed stood there for good."""
    man = Man(GOAL, flag=UNFLAGGED)
    shore = Shore(man)
    shore.yours = {VILLAGER: [(95, 60)]}
    _ = shore.turn()
    assert man.flag == LANDED
    assert shore.turn()[0][-1] == (95, 60)


def test_nobody_at_home_gets_the_mark_of_a_landing() -> None:
    man = Man(HARBOUR, flag=UNFLAGGED)
    shore = Shore(man)
    shore.yours = {VILLAGER: [(95, 60)]}
    assert [shore.turn() for _ in range(2)] == [{0: []}, {0: []}]
    assert man.flag == UNFLAGGED


def test_who_came_by_ship_is_marked_when_the_voyage_is_over() -> None:
    """Also who has walked to the goal since, and not who was left behind where the ship took the others."""
    by_the_beach, at_the_goal, left = (Man(at, flag=FLAGS["landing"]) for at in (BY_THE_BEACH, GOAL, HARBOUR))
    shore = Shore(by_the_beach, at_the_goal, left)
    shore.groups["landing"] = [by_the_beach, at_the_goal, left]
    shore.goals["gl-landing-step"], shore.goals["gl-time"], shore.goals["gl-landing-at"] = 4, 100, 100
    _ = shore.turn()
    assert by_the_beach.flag == LANDED
    assert at_the_goal.flag == LANDED
    assert left.flag != LANDED


@pytest.mark.parametrize(("mission", "number"), LANDINGS)
def test_the_landing_order_leaves_those_alone_who_were_sent_elsewhere(mission: str, number: int) -> None:
    (order,) = (
        actions
        for _, actions in _parts(_script(mission, number))
        if "up-target-point gl-inland-x" in actions and "up-set-target-point gl-beach-x" in actions
    )
    assert order.index("(up-remove-objects 1 73 == errand)") < order.index("(up-target-point")


@pytest.mark.parametrize(
    ("mission", "number", "across"),
    [(SOGA, 2, True), ("voices-of-babylon-4", 2, True), ("imperium-romanum-1", 2, False)],
)
def test_waves_leave_who_cannot_walk_home(mission: str, number: int, *, across: bool) -> None:
    """A wave is ordered from the place of its first man, so one who is over the water would mislead all."""
    picks = [rule for rule in rules(_script(mission, number)) if "c: wave)" in rule or "up-find-local" in rule]
    assert (
        any("(up-remove-objects 1 73 == errand)" in rule and "up-set-target-point gl-shore-x" in rule for rule in picks)
        == across
    )


@pytest.mark.parametrize(("mission", "number"), LANDINGS)
def test_the_escort_sails_before_the_timer_is_turned_off(mission: str, number: int) -> None:
    text = _script(mission, number)
    if "warship-class" in text or "up-find-local c: 922 c: 10" in text:
        assert text.index("up-find-local c: 922 c: 10") < text.index("(disable-timer 6)")


@pytest.mark.parametrize(("mission", "number"), LANDINGS)
def test_a_ship_waits_longer_only_for_a_siege_weapon_that_was_picked(mission: str, number: int) -> None:
    """Seen in the game: a Stone Thrower came when its ship was gone. It walks 0.6 tiles in a second."""
    landing = all_settings()[mission][str(number)].get("landing", {})
    text = _script(mission, number)
    assert "(defconst landing-boards 40)" in text
    if not landing.get("siege"):
        assert "gl-boards-more" not in text
        return
    (picked,) = (facts for facts, actions in _parts(text) if re.search(r"set-goal gl-boards-more [1-9]", actions))
    assert "up-compare-goal gl-found > 0" in picked
    more = re.search(r"set-goal gl-boards-more ([1-9]\d*)", text)
    assert more
    assert 40 + int(str(more[1])) >= landing.get("near", 30) / 0.6
    (waits,) = (actions for _, actions in _parts(text) if "(set-goal gl-landing-step 3)" in actions)
    assert "(up-modify-goal gl-landing-at g:+ gl-boards-more)" in waits


@pytest.mark.parametrize(("mission", "number"), LANDINGS)
def test_who_waits_for_a_ship_is_never_taken_for_landed(mission: str, number: int) -> None:
    """He waits where the ship does, and that is farther from the goal than a landed man may be."""
    original = load(MISSIONS[mission])
    player = original.players[number - 1]
    text = _script(mission, number)
    reach = re.search(r"\(defconst landed-reach (\d+)\)", text)
    goal = [re.search(rf"\(set-goal gl-inland-{axis} (\d+)\)", text) for axis in "xy"]
    start = (
        re.findall(r"\(set-goal gl-harbour-[xy] (\d+)\)", text)[:2]
        or [
            str(int(place))
            for thing in player.objects
            if object_name(thing.kind) in {"Light Transport", "Heavy Transport", "Dock"}
            for place in (thing.x, thing.y)
        ][:2]
    )
    assert reach
    assert goal[0]
    assert goal[1]
    if start:  # Who has neither a ship nor a Dock at the start builds them at home.
        place = int(str(goal[0][1])), int(str(goal[1][1]))
        assert math.dist(place, (int(start[0]), int(start[1]))) > int(str(reach[1])) + 10


def test_a_mark_that_the_script_has_lost_is_an_error() -> None:
    """The escort was once put at a comment, which was moved: it then stood behind the timer and never sailed."""
    with pytest.raises(ValueError, match="escort"):
        _ = _into("; nothing of the kind\n", "; escort\n", "(defrule)")


BABYLON = "voices-of-babylon-4"
TOWN, VILLAGERS = (69, 82), [(88, 74), (91, 74)]


def test_the_first_voyage_that_stood_by_its_beach_goes_on_with_the_second() -> None:
    """I Shall Return on Hard, 2026-12-28, from 28:33 to 45:03: the first crew never moved, the second went.

    Why is not known. Here the first has no mark of a landing, which by their places alone they should have.
    """
    first = [Man((50, 88), flag=UNFLAGGED, kind=THROWER), *(Man((51, 87), flag=UNFLAGGED) for _ in range(3))]
    second = [Man((58, 84), kind=THROWER), *(Man((58, 84)) for _ in range(3))]
    shore = Shore(*first, *second, mission=BABYLON)
    shore.yours = {BUILDING: [TOWN], VILLAGER: VILLAGERS}
    sent = _given(shore, turns=8)  # The throwers are looked at in turn, so the second takes longer.
    assert all(TOWN in places for places in sent)
    for man in shore.men:
        man.at = TOWN
    shore.yours = {VILLAGER: VILLAGERS}
    assert all(VILLAGERS[0] in places for places in _given(shore, turns=3))


def _given(shore: Shore, *, turns: int) -> list[list[Place]]:
    """Give where each man was sent, or what he was told to attack, in so many turns."""
    given = [list[Place]() for _ in shore.men]
    for _ in range(turns):
        for man, places in shore.turn().items():
            given[man] += places
        for men, target in shore.attacked:
            for man in men:
                given[shore.men.index(man)].append(target)
    return given


def test_a_thrower_that_stays_idle_with_a_target_in_reach_is_told_to_attack_it() -> None:
    thrower = Man(BY_THE_BEACH, kind=THROWER)
    shore = Shore(thrower)
    shore.yours = {BUILDING: [(70, 86)]}
    for _ in range(3):
        _ = shore.turn()
        assert shore.attacked == []  # So long it may be between two shots.
    _ = shore.turn()
    assert shore.attacked == [([thrower], (70, 86))]
    assert thrower.flag == ERRAND  # So the order of the landing does not take him from it.


def test_a_thrower_that_does_something_in_between_starts_its_minute_again() -> None:
    thrower = Man(BY_THE_BEACH, kind=THROWER)
    shore = Shore(thrower)
    shore.yours = {BUILDING: [(70, 86)]}
    for action in (IDLE, IDLE, BUSY, IDLE, IDLE, IDLE):
        thrower.action = action
        _ = shore.turn()
        assert shore.attacked == []


def test_nobody_without_a_mark_is_taken_where_his_own_soldiers_can_walk_to_the_beach() -> None:
    """In Imperium Romanum 1 soldiers of the town stand in the area."""
    own = Man((90, 20), flag=UNFLAGGED)
    shore = Shore(own, mission="imperium-romanum-1")
    shore.yours = {VILLAGER: [(120, 60)]}
    assert [place for place in shore.turn()[0] if place == (120, 60)] == []
