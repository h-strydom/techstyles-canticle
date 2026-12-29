"""Every mission, read from its built file: who stands how to whom, compared with the original.

Each difference has a line with its reason in alliances.json, and each line there has its difference.
"""

from functools import cache
from pathlib import Path

import pytest
from alliance_reading import Built, cannot_convert, differences, lopsided, read_built, said, without_a_war
from mission_reading import MISSIONS

from ror_missions import alliances
from ror_missions.comfort import switched_on
from ror_missions.kept import load
from ror_missions.layout import convert
from ror_missions.suite.all import ENTRIES
from ror_missions.suite.maps import planned, save
from ror_missions.written import read_written


@pytest.fixture(scope="module")
def folder(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("alliances")


@cache
def _built(name: str, folder: Path) -> Built:
    return read_built(convert(MISSIONS[name], folder, switched_on(), {}))


@pytest.mark.parametrize("name", MISSIONS)
def test_every_other_stance_than_the_originals_has_its_reason(name: str, folder: Path) -> None:
    original = load(MISSIONS[name])
    found, named = differences(original, _built(name, folder)), set(alliances.lines(name))
    unnamed = sorted(said(original, line) for line in found - named)
    stale = sorted(said(original, line) for line in named - found)
    assert not unnamed, f"{name}: no line with a reason in alliances.json for {unnamed}"
    assert not stale, f"{name}: alliances.json names what is no longer so: {stale}"


@pytest.mark.parametrize("name", MISSIONS)
def test_only_the_named_pairs_see_each_other_differently(name: str, folder: Path) -> None:
    found, named = lopsided(_built(name, folder)), alliances.one_sided(name)
    assert found == named, f"{name}: one-sided stances in the file {found}, named in alliances.json {named}"


@pytest.mark.parametrize("name", MISSIONS)
def test_whom_you_must_defeat_you_can_fight_and_whom_you_must_convert_is_no_ally(name: str, folder: Path) -> None:
    built = _built(name, folder)
    assert not without_a_war(built), f"{name}: you must defeat {without_a_war(built)}, and no war can begin"
    assert not cannot_convert(built), f"{name}: your allies {cannot_convert(built)} can only be won over by a Priest"


def test_alliances_name_missions_that_exist() -> None:
    assert alliances.missions_named() <= set(MISSIONS)


@pytest.mark.parametrize("number", range(len(planned(ENTRIES))))
def test_the_players_of_a_map_of_the_suite_see_each_other_alike(number: int, tmp_path: Path) -> None:
    path, _ = save(planned(ENTRIES)[number], tmp_path, str(number))
    players = read_written(path).players
    for one, player in enumerate(players):
        for other in range(len(players)):
            assert one == other or player.stances[other] == players[other].stances[one]
