"""The parts of a script are written apart, so this holds that no two of them keep a number in the same goal."""

import re
from collections import defaultdict
from functools import cache

import pytest

from ror_missions import forage, forage_search, loading, raids, two_shores
from ror_missions.cursor import UnreadableError
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

# From 29 on, a goal has one name in every script. Below that, each script deals them out to the numbers of its levels.
FIXED = 29
CALL_GOALS = {"gl-step", "gl-due"}  # And those that begin with what names a call.


@cache
def _scripts() -> dict[str, str]:
    missions = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
    return {
        f"{mission} {number}": script_for(missions[mission], mission, int(number))
        for mission, players in all_settings().items()
        for number in players
    }


def _goals(text: str) -> dict[str, int]:
    """Give every goal of a script. A place takes two: the one of its name ending in -x, and the next."""
    goals = {str(found[1]): int(found[2]) for found in re.finditer(r"\(defconst (gl-[\w-]+) (\d+)\)", text)}
    places = {f"{name[:-2]}-y": value + 1 for name, value in goals.items() if name.endswith("-x")}
    return places | goals


def test_no_script_keeps_two_things_in_one_goal() -> None:
    for script, text in _scripts().items():
        names: dict[int, list[str]] = defaultdict(list)
        for name, value in _goals(text).items():
            names[value].append(name)
        assert not {value: each for value, each in names.items() if len(each) > 1}, script


def test_a_goal_of_one_part_is_not_that_of_another() -> None:
    names: dict[int, set[str]] = defaultdict(set)
    for text in _scripts().values():
        for name, value in _goals(text).items():
            if value >= FIXED:
                names[value].add(name)
    assert not {value: each for value, each in names.items() if len(each) > 1 and not _alternatives(each)}


def _alternatives(names: set[str]) -> bool:
    """Say whether these are one goal of a landing and one of raids or foraging, which never stand in one script."""
    if len(names) == 2 and len(names & set(two_shores.GOALS)) == 1 and len(names & set(forage_search.GOALS)) == 1:
        return True
    # Siege weapons for a wall come to nobody with calls either (siege.py).
    breach = {each for each in names if each.startswith(("gl-breach-", "gl-throwers", "gl-siege-top"))}
    calls = {
        each
        for each in names
        if each.startswith(("gl-call-", "gl-post-", "gl-next-", "gl-over-")) or each in CALL_GOALS
    }
    if len(names) == 2 and len(breach) == 1 and len(calls) == 1:  # A script with calls has no breach (waves.py).
        return True
    of_raids = set(raids.GOALS | raids.POINTS | raids.OF_A_PARTY)
    of_raids |= {f"{name[:-2]}-y" for name in raids.POINTS if name.endswith("-x")}
    of_raids |= {f"{name}-{party}" for name in raids.OF_A_PARTY for party in raids.PARTIES}
    return len(names) == 2 and len(names & set(loading.GOALS)) == 1 and len(names & of_raids) == 1


def test_no_player_has_both_of_two_alternatives() -> None:
    both = [
        his for players in all_settings().values() for his in players.values() if "raids" in his and "landing" in his
    ]
    assert not both
    for players in all_settings().values():
        for his in players.values():
            if "raids" in his:
                with pytest.raises(UnreadableError):
                    _ = raids.raids({**his, raids.NEVER_WITH: {}}, {})


def test_no_town_forages_and_has_a_landing() -> None:
    both = [
        his
        for players in all_settings().values()
        for his in players.values()
        if his.get("town", {}).get("forages") and forage.NEVER_WITH in his
    ]
    assert not both
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == "glory-of-greece-1")
    player = load(mission).players[2]
    with pytest.raises(UnreadableError):
        _ = forage.forage(player, {"town": {"forages": True}, "landing": {}}, 100)
