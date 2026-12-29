"""A guard goes back to his post when no enemy is near it any more. In Greece 2 they stood where the fight was."""

import math
import re
from typing import final

import pytest
from mission_reading import rules

from ror_missions.guards_home import STRAYED, THERE, going_home, home_posts
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.our_scripts import NUMBERS
from ror_missions.settings import all_settings
from ror_missions.shores import WARSHIPS

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
ACROPOLIS = "glory-of-greece-2"
BACK = "up-target-point gl-back-x"
DISTANCE = "object-data-distance"


def _script() -> str:
    return script_for(load(MISSIONS[ACROPOLIS]), ACROPOLIS, 2)


def test_his_barracks_is_a_post() -> None:
    player = load(MISSIONS[ACROPOLIS]).players[1]
    (barracks,) = (thing for thing in player.objects if object_name(thing.kind) == "Barracks")
    assert any(math.dist(post, (barracks.x, barracks.y)) <= THERE for post in home_posts(player))


def _orders(enemy_until: int, seconds: int) -> list[int]:
    """Run the timing rules of one post, with an enemy near it up to a second. Give the seconds of the orders."""
    mine = rules(going_home([(20, 20)], 0))
    goals: dict[str, int] = {}
    given = list[int]()
    for second in range(seconds):
        goals["gl-time"] = second
        for rule in mine:
            facts, _, actions = rule.partition("=>")
            if "gl-found-others > 0" in facts and second >= enemy_until:
                continue
            if (due := re.search(r"gl-quiet c:>= (\d+)", facts)) and goals.get("gl-quiet", 0) < int(str(due[1])):
                continue
            if "gl-busy-0 0" in facts and goals.get("gl-busy-0", -1) != 0:
                continue
            for change in re.finditer(r"set-goal (gl-busy-0) (\d+)", actions):
                goals[str(change[1])] = int(str(change[2]))
            for change in re.finditer(r"up-modify-goal (\S+) g:(=|-) ([\w-]+)", actions):
                name, how, other = str(change[1]), str(change[2]), str(change[3])
                value = goals.get(other, 0)
                goals[name] = value if how == "=" else goals.get(name, 0) - value
            if BACK in actions:
                given.append(second)
    return given


def test_he_goes_back_20_to_30_seconds_after_the_last_enemy_is_gone() -> None:
    given = _orders(enemy_until=100, seconds=160)
    assert given
    assert 20 <= given[0] - 99 <= 30


def test_nobody_is_called_back_while_an_enemy_is_near() -> None:
    assert _orders(enemy_until=300, seconds=300) == []


def test_waves_and_whoever_still_fights_are_left_alone() -> None:
    text = _script()
    assert "(up-modify-group-flag 1 c: wave)" in text
    action, flag = NUMBERS["object-data-action"], NUMBERS["object-data-group-flag"]
    assert f"(up-remove-objects 1 {action} != -1)" in text
    assert f"(up-remove-objects 1 {flag} > 0)" in text


@final
class Stray:
    """One man, and what the searches of the call rules make of him."""

    def __init__(self, man: tuple[float, float], busy: tuple[int, ...], ashore: int, mark: int = -2) -> None:
        self.man, self.busy, self.ashore, self.mark = man, busy, ashore, mark
        self.goals: dict[str, int] = {}
        self.at: tuple[float, float] = (0.0, 0.0)
        self.near: tuple[float, float] = (0.0, 0.0)
        self.bounds = (0, 0)
        self.found = False

    def do(self, words: list[str]) -> None:
        match words:
            case ["set-goal", name, value]:
                self.goals[name] = int(value)
            case ["up-set-target-point", _]:
                self.at = (self.goals["gl-back-x"], self.goals["gl-back-y"])
            case ["up-filter-distance", "c:", low, "c:", high]:
                self.bounds, self.near = (int(low), int(high)), self.at
            case ["up-find-local", *_]:
                self.found = self.bounds[0] < math.dist(self.man, self.near) <= self.bounds[1]
            case ["up-remove-objects", _, "object-data-group-flag", how, value]:  # The mark of a group.
                met = {"!=": self.mark != int(value), ">": self.mark > int(value)}[how]
                self.found = self.found and not met
            case ["up-remove-objects", _, "object-data-distance", how, value]:
                self.found = self.found and not self._removed(how, value)
            case _:
                pass

    def _removed(self, how: str, value: str) -> bool:
        away = int(math.dist(self.man, self.at))  # What a script reads of a man is a whole number of tiles.
        if how == "g:<":
            return away < self.ashore
        if how == "c:<=":
            return away <= int(value)
        return away <= (16 if int(value.rsplit("-", 1)[1]) in self.busy else 0)


def _called(
    text: str, man: tuple[float, float], busy: tuple[int, ...] = (), ashore: int = 0, mark: int = -2
) -> list[int]:
    """Give the posts that call a man who stands somewhere, all of them due, by the rules of the search."""
    stray, called = Stray(man, busy, ashore, mark), list[int]()
    for rule in rules(text):
        facts, _, actions = rule.partition("=>")
        due = re.search(r"goal gl-busy-(\d+) 0", facts)
        if not due or int(str(due[1])) in busy:
            continue
        for action in re.finditer(r"\((up-[^()]*|set-goal [^()]*)\)", actions):
            words = str(action[1]).split()
            if words[0] == "up-target-point" and stray.found:
                called.append(int(str(due[1])))
                stray.found = False
            stray.do(words)
    return called


def called_to(mission: str, number: int, man: tuple[float, float]) -> list[tuple[int, int]]:
    """Give the posts to which the script of an opponent calls a man who stands somewhere."""
    text = script_for(load(MISSIONS[mission]), mission, number)
    own = [rule for rule in rules(text) if BACK in rule or "up-find-local" in rule or "gl-back-x" in rule]
    stray, found = Stray(man, (), 0), list[tuple[int, int]]()
    for rule in own:
        facts, _, actions = rule.partition("=>")
        if not re.search(r"goal gl-busy-(\d+) 0", facts):
            continue
        for action in re.finditer(r"\((up-[^()]*|set-goal gl-back[^()]*)\)", actions.partition("(defconst")[0]):
            words = str(action[1]).split()
            if words[0] == "up-target-point" and stray.found:
                found.append((stray.goals["gl-back-x"], stray.goals["gl-back-y"]))
                stray.found = False
            stray.do(words)
    return found


def _all_posts() -> list[tuple[str, list[tuple[int, int]]]]:
    return [
        (f"{name} {number}", posts)
        for name, players in all_settings().items()
        for original in [load(MISSIONS[name])]
        for number in players
        if (posts := home_posts(original.players[int(number) - 1]))
    ]


def test_whoever_strayed_is_called_to_his_nearest_post_alone() -> None:
    wrong = list[str]()
    for name, posts in _all_posts():
        assert len(posts) <= 30, name
        text = going_home(posts, 0)
        # Around every post, at several distances and in several directions.
        for post in posts:
            for away in (12, 19, 27):
                for x, y in ((1.0, 0.0), (0.0, -1.0), (-0.6, 0.8), (-0.7, -0.7)):
                    man = (post[0] + away * x, post[1] + away * y)
                    nearest = min(math.dist(man, each) for each in posts)
                    if not THERE + 0.5 < nearest <= STRAYED:
                        continue
                    called = _called(text, man)
                    if not called or max(math.dist(man, posts[one]) for one in called) > nearest + 3:
                        wrong.append(f"{name}: {man} is {nearest:.0f} from a post and goes {called}")
    assert not wrong, wrong[:5]


def test_whoever_defends_a_post_is_not_called_by_a_quiet_one() -> None:
    text = going_home([(20, 20), (50, 20)], 0)
    assert _called(text, (38, 20)) == [1]  # 18 from the one and 12 from the other.
    assert _called(text, (36, 20), busy=(0,)) == []  # 16 from the post with the enemy.
    assert _called(text, (36, 20)) == [0, 1]  # Nearly as near to both.
    assert _called(text, (34, 20), busy=(1,)) == []


def test_whoever_is_ashore_is_not_called_back() -> None:
    text = going_home([(20, 20)], 0, [(37, 20)])
    assert _called(text, (35, 20), ashore=10) == []
    assert _called(text, (35, 20)) == [0]


def test_a_ship_is_no_post_for_soldiers() -> None:
    player = load(MISSIONS["ascent-of-egypt-9"]).players[1]
    posts = home_posts(player)
    soldiers = [(t.x, t.y) for t in player.objects if object_name(t.kind) not in WARSHIPS]
    assert posts
    assert all(any(math.dist(post, place) < 2 for place in soldiers) for post in posts)


@pytest.mark.parametrize(("mark", "called"), [(-2, True), (0, True), (1, False), (2, False)])
def test_whoever_was_in_a_wave_once_is_called_back_like_the_others(mark: int, *, called: bool) -> None:
    """Whether a mark that is taken off reads -2 again or 0 is not known, and both mean that he is in no group."""
    text = going_home([(20, 20)], 0)
    assert bool(_called(text, (35, 20), mark=mark)) == called
