"""Every mission, read from its built file: who stands how to whom, compared with the original.

Each difference has a line with its reason in alliances.json, and each line there has its difference.
"""

from pathlib import Path

import pytest
from alliance_reading import Built, built_of, cannot_convert, differences, lopsided, said, to_defeat, without_a_war
from built_missions import readings
from mission_reading import MISSIONS

from ror_missions import alliances
from ror_missions.changes import ALLY, NEUTRAL
from ror_missions.kept import load
from ror_missions.suite.all import ENTRIES
from ror_missions.suite.maps import planned, save
from ror_missions.written import read_written


@pytest.fixture(scope="module")
def built() -> dict[str, Built]:
    return {name: built_of(reading) for name, reading in readings(MISSIONS).items()}


@pytest.mark.parametrize("name", MISSIONS)
def test_every_other_stance_than_the_originals_has_its_reason(name: str, built: dict[str, Built]) -> None:
    original = load(MISSIONS[name])
    found, named = differences(original, built[name]), set(alliances.lines(name))
    unnamed = sorted(said(original, line) for line in found - named)
    stale = sorted(said(original, line) for line in named - found)
    assert not unnamed, f"{name}: no line with a reason in alliances.json for {unnamed}"
    assert not stale, f"{name}: alliances.json names what is no longer so: {stale}"


@pytest.mark.parametrize("name", MISSIONS)
def test_only_the_named_pairs_see_each_other_differently(name: str, built: dict[str, Built]) -> None:
    found, named = lopsided(built[name]), alliances.one_sided(name)
    assert found == named, f"{name}: one-sided stances in the file {found}, named in alliances.json {named}"


@pytest.mark.parametrize("name", MISSIONS)
def test_you_can_fight_whom_you_must_defeat_and_convert_whom_only_a_priest_wins(
    name: str, built: dict[str, Built]
) -> None:
    his = built[name]
    assert not without_a_war(his), f"{name}: you must defeat {without_a_war(his)}, and no war can begin"
    assert not cannot_convert(his), f"{name}: your allies {cannot_convert(his)} can only be won over by a Priest"


@pytest.mark.parametrize("name", MISSIONS)
def test_alliances_are_locked_unless_you_have_to_change_them(name: str, built: dict[str, Built]) -> None:
    needed = bool(built[name].later)  # A war that a trigger can begin is one that you can begin by hand.
    assert built[name].locked is not needed


def test_every_reason_says_something() -> None:
    named = {why for name in MISSIONS for why in alliances.lines(name).values()}
    assert named
    assert all(why.strip() for why in named)


def test_alliances_name_missions_that_exist() -> None:
    assert alliances.missions_named() <= set(MISSIONS)


@pytest.mark.parametrize("number", range(len(planned(ENTRIES))))
def test_the_players_of_a_map_of_the_suite_see_each_other_alike(number: int, tmp_path: Path) -> None:
    path, _ = save(planned(ENTRIES)[number], tmp_path, str(number))
    players = read_written(path).players
    for one, player in enumerate(players):
        for other in range(len(players)):
            assert one == other or player.stances[other] == players[other].stances[one]


def test_an_opponent_starts_as_your_enemy_except_where_the_mission_is_about_peace(built: dict[str, Built]) -> None:
    """An opponent is whom you must defeat, or who is neutral to you in the original (rules/README.md)."""
    peaceful = set[tuple[str, int]]()
    for name, his in built.items():
        neutral = {
            number + 1 for number, stance in enumerate(load(MISSIONS[name]).players[0].stances) if stance == NEUTRAL
        }
        for other in (neutral | to_defeat(his)) - {1}:
            if (1, other) in his.stances and ALLY in (his.stances[1, other], his.stances[other, 1]):
                peaceful.add((name, other))
    assert peaceful == {("yamato-6", 2)}  # The Soga: allies in the original, who ask for tribute.
