"""A transport leaves for the person only with soldiers aboard (4344).

The person, 2026-12-29, of Lord of the Euphrates: "en sends empty transports". The rules of the script are run here on
his ships and the men who were picked for one. Both readings of a search are tried: it does not find who is aboard, or
finds him where the ship is.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass, field

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

LANDERS = [
    (mission, int(number))
    for mission, players in all_settings().items()
    for number, his in players.items()
    if "landing" in his
]
MISSION = ("voices-of-babylon-7", 3)
PAUSE = 360
PERFECT = ("voices-of-babylon-2", "voices-of-babylon-4")


@dataclass
class Harbour:
    """His transports and those who were picked for one. The one at the harbour comes first in `ships`."""

    picked: int
    aboard: int = 0
    found_aboard: bool = False  # Whether a search finds who is aboard.
    goals: dict[str, int] = field(default_factory=dict)
    ships: tuple[float, ...] = (0.7, 3.3)  # How far each transport lies from the harbour, in tiles.
    dead: int = 0  # So many of those who were picked fell on the way to the ship.
    target: str = ""  # The object that the orders speak of.
    sailed: int = 0
    orders: int = 0
    released: int = 0
    found: list[str] = field(default_factory=list)  # What the last search found. It stays for the next rule.

    def __post_init__(self) -> None:
        self.goals |= {
            "gl-landing-step": 3,
            "gl-landing-size": 5,
            "gl-picked": self.picked,
            "gl-landing-at": 120,
        }  # Due at the first pass.
        self.goals |= {"gl-landing-pause": PAUSE, "gl-time": 100}

    def wait(self, text: str, seconds: int = 200) -> None:
        """Run the rules of the step in which the ship waits, every 20 seconds."""
        names = {found[1]: int(found[2]) for found in re.finditer(r"\(defconst (\S+) (-?\d+)\)", text)}
        mine = [r.partition("(defconst")[0] for r in rules(text)]
        mine = [
            r
            for r in mine
            if "(goal gl-landing-step 3)" in r.partition("=>")[0]
            # The ship is chosen before they are told to board, and at sea the order to unload comes again and again.
            or ("(goal gl-landing-step 2)" in r and "(up-get-object-data " in r)
            or ("(goal gl-landing-step 4)" in r.partition("=>")[0] and "(up-target-point gl-beach-x 9 " in r)
        ]
        self.goals["gl-landing-step"], step = 2, self.goals["gl-landing-step"]
        for rule in mine:
            self._run(rule, names)
        self.goals["gl-landing-step"] = step
        for _ in range(seconds // 20):
            self.goals["gl-time"] += 20
            for rule in mine:
                self._run(rule, names)

    def _run(self, rule: str, names: dict[str, int]) -> None:
        facts, _, actions = rule.partition("=>")
        if all(self._holds(line) for line in _lines(facts)):
            self._do(_lines(actions), names)

    def _value(self, how: str, word: str, names: dict[str, int]) -> int:
        if how.startswith("g:"):
            return self.goals.get(word, 0)
        return names[word] if word in names else int(word)

    def _holds(self, words: list[str]) -> bool:
        match words:
            case ["timer-triggered", _] | ["or", "(timer-triggered", *_]:
                return True
            case ["goal", name, value]:
                return self.goals.get(name, 0) == int(value)
            case ["up-compare-goal", name, how, other]:
                against = self.goals.get(other, 0) if how.startswith("g:") else int(other)
                held = self.goals.get(name, 0)
                return {"<": held < against, ">=": held >= against, ">": held > against}[how.rpartition(":")[2]]
            case _:
                raise AssertionError(f"This harbour does not know the fact {words}.")

    def _do(self, actions: list[list[str]], names: dict[str, int]) -> None:
        for words in actions:
            match words:
                case ["set-goal", name, value]:
                    self.goals[name] = self._value("c:", value, names)
                case ["up-modify-goal", name, how, value]:
                    one, other = self.goals.get(name, 0), self._value(how, value, names)
                    self.goals[name] = _changed(how.partition(":")[2], one, other)
                case ["up-get-search-state", name]:
                    self.goals[name] = len(self.found)
                case ["up-target-point", _, "9", *_]:  # Unload.
                    assert self.found == ["ship 0"]  # The one with the men, and no other.
                    self.sailed = 1
                case ["up-set-target-object", _, _, "0"]:
                    self.target = self.found[0] if self.found else self.target
                case ["up-get-object-data", _, name]:
                    self.goals[name] = int(self.target.split()[1])
                case ["up-target-objects", _, "7", *_]:  # Go aboard.
                    self.orders += 1
                case ["up-modify-group-flag", "0", *_]:
                    self.released += 1
                case _:
                    self._search(words)

    def _search(self, words: list[str]) -> None:
        match words:
            case ["up-full-reset-search"] | ["up-reset-search", "1", *_]:
                self.found = []
            case ["up-find-local", _, "920", *_]:  # Transports.
                self.found += [f"ship {number}" for number in range(len(self.ships))]
            case ["up-set-group", _, _, "landing"]:  # Who of them lives.
                self.found += ["living"] * (self.picked - self.dead)
            case ["up-clean-search", _, "44", order]:
                self.found.sort(key=lambda each: self.ships[int(each.split()[1])], reverse=order == "2")
            case ["up-remove-objects", _, "0", how, name]:  # By its number.
                same = how == "g:=="
                self.found = [each for each in self.found if (int(each.split()[1]) == self.goals[name]) != same]
            case ["up-find-local", _, "906", *_]:  # Infantry.
                self.found += ["on land"] * (self.picked - self.aboard - self.dead)
                self.found += ["aboard"] * (self.aboard if self.found_aboard else 0)
            case ["up-remove-objects", _, "44", "c:<=", _]:  # By distance.
                self.found = [each for each in self.found if each != "aboard"]
            case ["up-remove-objects", _, "-1", "c:>=", most]:  # By index.
                self.found = self.found[: int(most)]
            case _:
                pass


def _changed(how: str, one: int, other: int) -> int:
    match how:
        case "=":
            return other
        case "+":
            return one + other
        case "-":
            return one - other
        case "/":
            return one // other
        case "min":
            return min(one, other)
        case "max":
            return max(one, other)
        case _:
            raise AssertionError(f"This harbour does not know how {how} changes a goal.")


def _lines(part: str) -> list[list[str]]:
    return [line[1].split() for line in re.finditer(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)]


def _script() -> str:
    return script_for(load(MISSIONS[MISSION[0]]), *MISSION)


@pytest.mark.parametrize("found_aboard", [False, True])
def test_no_transport_leaves_empty(found_aboard: bool) -> None:
    harbour = Harbour(picked=5, found_aboard=found_aboard)
    harbour.wait(_script())
    assert harbour.sailed == 0
    assert harbour.orders == 3  # They were told again to board.
    assert harbour.released == 1  # Those on land go home,
    assert harbour.goals["gl-landing-step"] == 0
    assert harbour.goals["gl-landing-at"] >= PAUSE  # and he tries again after the pause.


@pytest.mark.parametrize("found_aboard", [False, True])
@pytest.mark.parametrize(("picked", "aboard", "sails"), [(5, 2, False), (5, 3, True), (1, 1, True), (2, 2, True)])
def test_it_leaves_with_half_a_ship_or_all_who_were_picked(
    picked: int, aboard: int, sails: bool, found_aboard: bool
) -> None:
    harbour = Harbour(picked=picked, aboard=aboard, found_aboard=found_aboard)
    harbour.wait(_script())
    assert harbour.sailed == int(sails)


def test_men_who_still_walk_when_the_time_to_board_is_over_get_once_more() -> None:
    """With 3 of 6 aboard the ship sailed at once and left the others (Vengeance, 2026-12-30)."""
    harbour = Harbour(picked=6, aboard=3)
    harbour.goals |= {"gl-landing-size": 6, "gl-onshore": 6}
    harbour.wait(_script(), seconds=20)  # The time to board is over at once.
    assert (harbour.sailed, harbour.orders) == (0, 1)  # They are told again.
    harbour.wait(_script())
    assert harbour.sailed == 1  # With half a ship, at the second end.


def test_who_is_aboard_a_ship_that_stayed_counts_for_the_next_voyage() -> None:
    text = _script()
    harbour = Harbour(picked=5, aboard=2)
    harbour.wait(text)
    harbour.picked, harbour.aboard = 2, 1  # The next one who was picked, and one who did not make it.
    harbour.goals |= {"gl-landing-step": 3, "gl-picked": 2, "gl-landing-at": 0}
    harbour.wait(text)
    assert harbour.sailed == 1


@pytest.mark.parametrize(("mission", "number"), LANDERS)
def test_every_one_who_lands_counts_who_is_aboard(mission: str, number: int) -> None:
    mine = rules(script_for(load(MISSIONS[mission]), mission, number))
    sailing = [r for r in mine if "(set-goal gl-landing-step 4)" in r]
    assert sailing
    for rule in sailing:  # Half a ship at least, or nobody of the picked on land for two looks.
        early = "(up-compare-goal gl-onshore < 1)" in rule and "(up-compare-goal gl-living > 0)" in rule
        assert "(up-compare-goal gl-aboard g:>= gl-least)" in rule or early


@pytest.mark.parametrize("ships", [(0.7, 3.3), (1.0, 3.0, 8.0, 15.0, 30.0)])
def test_the_order_to_unload_goes_to_the_ship_with_the_men_and_to_no_other(ships: tuple[float, ...]) -> None:
    """It went to the ship farthest from the harbour, in the same pass in which the loaded one still lay there."""
    harbour = Harbour(picked=5, aboard=5, ships=ships)
    harbour.wait(_script())  # The harbour fails on an order to any other ship.
    assert harbour.sailed == 1


def test_the_dead_are_not_counted_as_aboard() -> None:
    """All five killed at the harbour, and the ship sailed empty."""
    harbour = Harbour(picked=5, dead=5)
    harbour.wait(_script())
    assert harbour.sailed == 0


def test_one_who_fell_on_the_beach_is_not_waited_for() -> None:
    home = [r for r in _mine() if "(set-goal gl-emptied 1)" in r]
    assert [r for r in home if "(up-compare-goal gl-onshore g:== gl-ashore-before)" in r]


def _mine() -> list[str]:
    return rules(_script())


def test_the_ship_goes_home_as_soon_as_all_are_ashore() -> None:
    """It stood empty at the person's beach for a minute and more."""
    home = [r for r in _mine() if "(set-goal gl-emptied 1)" in r]
    assert home
    assert [r for r in home if "(up-compare-goal gl-onshore g:>= gl-living)" in r]
    assert all("gl-harbour-x" in r for r in home)
    unloading = [r for r in _mine() if "(up-target-point gl-beach-x 9 " in r and "(goal gl-landing-step 4)" in r]
    assert unloading
    assert all("(goal gl-emptied 0)" in r for r in unloading if "gl-landing-at" in r.partition("=>")[0] and "<" in r)


def test_the_warships_stay_with_the_transport_until_it_is_near() -> None:
    """They sailed ahead, and it came behind them alone."""
    follow = [r for r in _mine() if "(up-compare-goal gl-escort-far > 16)" in r]
    assert follow
    assert all("(up-modify-goal gl-dest-x g:= gl-escort-x)" in r for r in follow)


def test_the_transport_is_trained_before_another_warship() -> None:
    """With 1918 wood and no transport he built none: his one Dock was busy with warships."""
    text = _script()
    assert 0 <= text.find("(train 545)") < text.find("(train 539)")


@pytest.mark.parametrize("found_aboard", [False, True])
def test_it_sails_as_soon_as_all_are_aboard(found_aboard: bool) -> None:
    """Seen 2026-12-30: the loaded ship lay still for 50 to 60 seconds."""
    harbour = Harbour(picked=5, aboard=5, found_aboard=found_aboard)
    harbour.goals |= {"gl-landing-at": 500, "gl-onshore": 5}
    harbour.wait(_script(), seconds=40)
    assert harbour.sailed == 1
    waiting = Harbour(picked=5, aboard=4, found_aboard=found_aboard)
    waiting.goals |= {"gl-landing-at": 500, "gl-onshore": 5}
    waiting.wait(_script(), seconds=40)
    assert waiting.sailed == 0  # One is still on his way.


def test_the_warships_wait_at_the_harbour_while_the_men_board() -> None:
    boarding = [r for r in rules(_script()) if "(goal gl-landing-step 3)" in r and "(up-find-local c: 922 " in r]
    (sent,) = (r for r in boarding if "(up-target-point " in r)
    assert "(up-target-point gl-harbour-x " not in sent  # Beside the ship, not where it loads (4354).


@pytest.mark.parametrize(("mission", "number"), [each for each in LANDERS if each[0] in PERFECT])
def test_a_mission_that_is_perfect_keeps_the_pace_of_its_landings(mission: str, number: int) -> None:
    """The user calls The Tigris Valley and I Shall Return perfect, with their landings."""
    assert "timer-triggered 8" not in script_for(load(MISSIONS[mission]), mission, number)


@pytest.mark.parametrize(("mission", "number"), [each for each in LANDERS if each[0] not in PERFECT])
def test_every_kind_that_is_picked_for_a_ship_is_counted_and_ordered_onward(mission: str, number: int) -> None:
    """A Slinger on his way was counted as living and never as on land, so the ship sailed without him."""
    mine = [r.partition("(defconst")[0] for r in rules(script_for(load(MISSIONS[mission]), mission, number))]
    picked = _kinds(r for r in mine if "(goal gl-picking 1)" in r or "(set-goal gl-picking 1)" in r)
    counts = [_kinds([r]) for r in mine if "(up-get-point 12 gl-ship-x)" in r]  # At the harbour and at the beach.
    assert picked
    assert len([each for each in counts if each]) == 2
    assert all(each >= picked for each in counts if each)
    # A landed Slinger stayed on the beach: every rule that takes foot soldiers takes each kind, siege weapons apart.
    ashore = [r for r in mine if "(up-compare-goal gl-ashore > 0)" in r.partition("=>")[0]]
    takers = [_kinds([r]) for r in ashore if "(up-find-local c: 906 " in r]
    assert takers
    assert all(each >= picked - {"913"} for each in takers), takers


def _kinds(found: Iterable[str]) -> set[str]:
    named = [str(kind[1]) for rule in found for kind in re.finditer(r"\(up-find-local c: (\S+) c: \d+\)", rule)]
    return {"slinger-class" if kind == "944" else kind for kind in named} - {"920"}  # The ship.
