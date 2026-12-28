"""On Hard a town that fights keeps as many buildings that train as its economy can feed (#4286).

The owner, 2026-12-28, after playing: 4 or 5 on a full economy, fewer on a smaller one, more on a larger one.
"""

import re
from collections import Counter

import pytest
from mission_reading import MISSIONS, rules
from stand_in import COMPARE

from ror_missions.army_defaults import with_army
from ror_missions.economy import settle
from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.production import ECONOMY, order, weights
from ror_missions.settings import all_settings, numbers, rome_id

CANAAN = ("ascent-of-egypt-12", 2)
BARRACKS, RANGE, STABLE = rome_id("Barracks"), rome_id("Archery Range"), rome_id("Stable")
HARD = "(difficulty <= 1)"


def _script(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _built(standing: dict[int, int], villagers: int, wood: int = 1000, passes: int = 12) -> Counter[int]:
    """Run the rules that build, pass by pass. A building stands in the next one."""
    text = _script(*CANAAN)
    own = [rule.partition("(defconst")[0] for rule in rules(text)]  # What follows a rule is not its own.
    own = [rule for rule in own if re.search(r"gl-(target|built|makers)\b", rule) and "gl-over" not in rule]
    goals: dict[str, int] = {"gl-villagers": villagers}
    there = Counter(standing)
    for _ in range(passes):
        coming = list[int]()
        for rule in own:
            facts, _, actions = rule.partition("=>")
            if not _holds(facts, goals, there, coming, wood):
                continue
            for action in re.finditer(r"\(([^()]+)\)", actions):
                _do(str(action[1]).split(), goals, there, coming)
        assert len(coming) <= 1  # One at a time.
        there.update(coming)
    return there


def _holds(facts: str, goals: dict[str, int], there: Counter[int], coming: list[int], wood: int) -> bool:
    for found in re.finditer(r"\(([^()]+)\)", facts):
        match str(found[1]).split():
            case ["difficulty", "<=", "1"]:
                held = True
            case ["goal", name, value]:
                held = goals[name] == int(value)
            case ["up-compare-goal", name, how, other]:
                by = goals[other] if how.startswith("g:") else int(other)
                held = COMPARE[how.rpartition(":")[2]](goals[name], by)
            case ["building-type-count-total", kind, "<", count]:
                held = there[int(kind)] < int(count)
            case ["up-pending-objects", "c:", kind, "<", "1"]:
                held = int(kind) not in coming
            case ["wood-amount", ">=", least]:
                held = wood >= int(least)
            case ["can-build", _]:
                held = True
            case other:
                raise AssertionError(other)
        if not held:
            return False
    return True


def _do(words: list[str], goals: dict[str, int], there: Counter[int], coming: list[int]) -> None:
    match words:
        case ["set-goal", name, value]:
            goals[name] = int(value)
        case ["up-get-fact", "building-type-count-total", kind, name]:
            goals[name] = there[int(kind)]
        case ["up-modify-goal", name, "g:+", other]:
            goals[name] += goals[other]
        case ["build", kind]:
            coming.append(int(kind))
        case other:
            raise AssertionError(other)


def test_the_kinds_he_uses_most_get_their_buildings_first() -> None:
    assert order(weights(all_settings()[CANAAN[0]]["2"])) == [
        *("Archery Range", "Barracks", "Archery Range", "Archery Range", "Barracks", "Archery Range")
    ]


@pytest.mark.parametrize(
    ("villagers", "standing", "total"),
    [
        (8, {}, 2),
        (15, {}, 2),
        (16, {}, 3),
        (30, {}, 4),
        (33, {}, 5),
        (40, {}, 6),
        (8, {BARRACKS: 2, RANGE: 1}, 3),  # What stands is kept, and nothing is added.
        (27, {BARRACKS: 2, RANGE: 1}, 4),
    ],
)
def test_the_economy_says_how_many_train(villagers: int, standing: dict[int, int], total: int) -> None:
    found = _built(standing, villagers)
    assert found[BARRACKS] + found[RANGE] == total
    assert not found[STABLE]  # He trains no riders at the start, so none is added for them.


def test_nothing_is_built_without_wood_to_spare() -> None:
    assert not _built({}, 27, wood=299)


@pytest.mark.parametrize(("mission", "number"), [("ascent-of-egypt-7", 3), ("imperium-romanum-4", 4)])
def test_calm_and_weak_towns_are_as_they_were(mission: str, number: int) -> None:
    assert "gl-target" not in _script(mission, number)


def test_only_hard_builds_and_wants_more() -> None:
    for rule in rules(_script(*CANAAN)):
        own = rule.partition("(defconst")[0]
        if "gl-target" in own or "gl-part" in own:
            assert HARD in own.partition("=>")[0], own


def test_more_buildings_mean_more_soldiers() -> None:
    """One rule trains each kind, up to a number that follows the sheet and is larger on Hard."""
    text = _script(*CANAAN)
    trains = [rule for rule in rules(text) if "(train " in rule and "gl-count-" in rule]
    assert trains
    assert all(re.search(r"gl-count-\d+ g:< gl-more-\d+", rule) for rule in trains)
    assert "(up-modify-goal gl-part c:/ 4)" in text  # A quarter for each building beyond two.
    assert re.search(r"up-modify-goal gl-more-1 g:= gl-wanted-1", text)


def test_a_town_by_sea_goes_for_docks_alone() -> None:
    assert set(weights(all_settings()["ascent-of-egypt-10"]["2"])) == {"Dock"}


def test_most_towns_of_hard_go_for_four_or_five_and_six_stays_rare() -> None:
    """The owner: 4 or 5 on a full economy, more only for a larger one."""
    found = list[int]()
    for mission, players in all_settings().items():
        for number, his in players.items():
            if weights(his) or (his.get("attack", {}).get("how") == "ships" and "town" in his):
                player = load(MISSIONS[mission]).players[int(number) - 1]
                settled = with_army(settle(player, his), player)
                if not weights(settled):
                    continue
                villagers = numbers("hard", settled)["gl-villagers-wanted"]
                target = max(target for least, target in ECONOMY if villagers >= least)
                found.append(min(target, settled.get("paid", {}).get("hard", {}).get("makers", target)))
    count = Counter(found)
    assert count[4] + count[5] > len(found) / 2, count
    assert count[6] <= len(found) * 0.15, count
    assert count[2] <= len(found) * 0.15, count
