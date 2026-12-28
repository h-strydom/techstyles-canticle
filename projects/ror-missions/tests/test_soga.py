"""Yamato 6, played twice on Moderate on 2026-12-28: landings of one or two archers, and the Soga starve.

Four Composite Bowmen and two Stone Throwers of a wave by land stood at the river from minute 6 to 30, because your
town lay across it. The search for passengers took as many as the ship holds and only then left out who was in the
wave. He starts without a villager, and no Farm was begun before the eighth.
"""

import re
from dataclasses import dataclass

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings
from ror_missions.signals import MOVED, signal

SOGA = "yamato-6"
HOME = "(up-target-point gl-home-x"


def _script(mission: str = SOGA, number: int = 2) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _parts(text: str) -> list[tuple[str, str]]:
    """Give the facts and actions of each rule, without what stands before the next one."""
    return [
        (facts, actions.partition("(defconst")[0]) for facts, _, actions in (r.partition("=>") for r in rules(text))
    ]


@dataclass(frozen=True)
class Man:
    kind: str
    out: bool = False  # With the wave.


def _boards(men: list[Man]) -> list[Man]:
    """Run the search of the passengers on men who all stand at the harbour. Give who is picked."""
    parts = _parts(_script())
    # Too long for one rule, so the first of the two says that the second is to run.
    first, second = (
        actions
        for _, actions in parts
        if "(set-goal gl-picking 1)" in actions or "(up-create-group 0 0 c: landing)" in actions
    )
    actions = first + second
    numbers = {"gl-landing-siege": 1, "gl-landing-size": 5}
    found: list[Man] = []
    for line in re.finditer(r"\(([^()]*)\)", actions):
        match str(line[1]).split():
            case ["up-find-local", "c:", kind, how, most]:
                many = numbers[most] if how == "g:" else int(most)
                found += [man for man in men if man.kind == kind and man not in found][:many]
            case ["up-remove-objects", _, "73", "==", "wave"]:  # The mark of a group.
                found = [man for man in found if not man.out]
            case ["up-remove-objects", _, "-1", "g:>=", most]:  # The place in the search.
                found = found[: numbers[most]]
            case _:
                pass
    return found


def test_the_ship_takes_who_is_free_although_others_of_each_kind_are_out() -> None:
    bow, stone = "900", "913"  # The classes of the game.
    men = [*(Man(bow, out=True) for _ in range(4)), *(Man(stone, out=True) for _ in range(2))]
    men += [Man(bow) for _ in range(10)] + [Man(stone), Man(stone)]
    picked = _boards(men)
    assert not [man for man in picked if man.out]
    assert [man.kind for man in picked] == [stone, *[bow] * 4]


def test_he_comes_by_land_no_more_once_you_have_moved() -> None:
    parts = _parts(_script())
    event = f"event-detected trigger {signal(MOVED, 2)}"
    ((_, stops),) = ((facts, actions) for facts, actions in parts if event in facts and HOME in actions)
    for wanted in ("(set-goal gl-cut-off 1)", "(up-reset-group c: wave)", "(up-modify-group-flag 0 c: wave)"):
        assert wanted in stops
    assert stops.index(HOME) < stops.index("(up-reset-group c: wave)")
    picks = [facts for facts, actions in parts if "(up-create-group 0 0 c: wave)" in actions]
    assert picks
    assert all("(goal gl-cut-off 0)" in facts for facts in picks)


@pytest.mark.parametrize(("mission", "number"), [("imperium-romanum-1", 2), ("ascent-of-egypt-12", 2)])
def test_who_has_no_moving_person_comes_by_land_as_before(mission: str, number: int) -> None:
    assert "gl-cut-off" not in _script(mission, number)


def _farms(villagers: int, food: int, farms: int) -> bool:
    """Say whether a rule begins a Farm for a town that wants five."""
    values = {"gl-villagers": villagers, "gl-farms": farms, "gl-farms-wanted": 5, "gl-villagers-wanted": 16}

    def holds(fact: str) -> bool:
        match fact.split():
            case ["up-compare-goal", name, how, other]:
                value = values[other] if how.startswith("g:") else int(other)
                return {"<": values[name] < value, ">=": values[name] >= value}[how.removeprefix("g:")]
            case ["food-amount", "<", value]:
                return food < int(value)
            case ["or", *_]:
                return any(holds(str(one[1])) for one in re.finditer(r"\(([^()]*)\)", fact))
            case _:
                return True  # It can be built, and none waits.

    return any(
        all(holds(str(line[1])) for line in re.finditer(r"^\s*\((.*)\)\s*$", facts, re.MULTILINE))
        for facts, actions in _parts(_script())
        if "(build farm-first)" in actions and "gl-moved-" not in facts
    )


def test_a_town_that_is_short_of_food_farms_with_its_first_villagers() -> None:
    assert _farms(villagers=1, food=0, farms=0)
    assert _farms(villagers=4, food=30, farms=1)


def test_only_a_town_that_starts_without_a_villager_farms_so_early() -> None:
    """Read from the maps: a change for every town that begins with a few was not measured."""
    early = set[tuple[str, int]]()
    bare = set[tuple[str, int]]()
    for mission, players in all_settings().items():
        original = load(MISSIONS[mission])
        for number, his in players.items():
            if "town" not in his:
                continue
            theirs = original.players[int(number) - 1].objects
            if not any(object_name(thing.kind) == "Villager" for thing in theirs):
                bare.add((mission, int(number)))
            if "(up-compare-goal gl-villagers < 8)" in _script(mission, int(number)):
                early.add((mission, int(number)))
    assert early == bare
    assert (SOGA, 2) in bare


def test_the_first_farms_leave_wood_for_the_rest() -> None:
    assert not _farms(villagers=4, food=30, farms=2)  # Two until there are eight villagers.
    assert not _farms(villagers=4, food=300, farms=0)
    assert not _farms(villagers=0, food=0, farms=0)
    assert _farms(villagers=8, food=300, farms=2)
