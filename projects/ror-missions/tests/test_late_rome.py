"""Reads the scripts and triggers of Ave Caesar, Imperium Romanum and Enemies of Rome."""

import re

import pytest

from ror_missions import settings
from ror_missions.changes import guards, still
from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name
from ror_missions.opponents import script_for
from scenarios.library import Scenario

CAMPAIGNS = ("ave-caesar", "imperium-romanum", "enemies-of-rome")
MISSIONS = {
    short_name(mission): load(mission) for mission in all_missions(KEPT) if short_name(mission).startswith(CAMPAIGNS)
}
# Who has no script and no stance, because nothing of his can do anything: an empty city, and two allies who only wait.
IDLE = {"imperium-romanum-2": {2}, "imperium-romanum-3": {5}, "enemies-of-rome-2": {5}}


def _script(mission: str, number: int) -> str:
    return script_for(MISSIONS[mission], mission, number)


def _rules(text: str) -> list[str]:
    return text.split("(defrule")[1:]


def _ended(mission: str) -> Scenario:
    original = MISSIONS[mission]
    scenario, ids = laid_out(original, mission)
    end(scenario, original, ids, mission, Comfort())
    return scenario


def test_all_thirteen_missions_are_here() -> None:
    counts = [sum(name.startswith(campaign) for name in MISSIONS) for campaign in CAMPAIGNS]
    assert counts == [4, 5, 4]


@pytest.mark.parametrize("mission", MISSIONS)
def test_every_computer_player_has_a_part(mission: str) -> None:
    scripted = {int(number) for number in settings.all_settings().get(mission, {})}
    parts = scripted | set(guards(mission)) | set(still(mission)) | IDLE.get(mission, set[int]())
    assert parts == {player.number for player in MISSIONS[mission].players[1:]}


@pytest.mark.parametrize("mission", MISSIONS)
def test_every_mission_can_be_won(mission: str) -> None:
    triggers = _ended(mission).trigger_manager.triggers
    winners = {effect.source_player for trigger in triggers for effect in trigger.effects if effect.effect_type == 13}
    assert 1 in winners


def test_crassus_marches_from_farm_to_farm_of_the_slaves() -> None:
    text = _script("enemies-of-rome-3", 2)
    assert "(set-strategic-number sn-focus-player-number 3)" in text
    stops = [rule for rule in _rules(text) if re.search(r"\(goal gl-stop \d\)", rule)]
    assert len(stops) == 7
    for rule in stops:  # A wave counts once, and no more stops come when everybody is after the person.
        assert "(goal gl-stopped 0)" in rule
        assert "(goal gl-struck 0)" in rule


def test_all_of_crassus_turns_on_the_person_when_he_is_hit() -> None:
    (turns,) = (rule for rule in _rules(_script("enemies-of-rome-3", 2)) if "(set-goal gl-struck 1)" in rule)
    assert "(up-compare-goal gl-struck-player == 1)" in turns
    assert "(set-strategic-number sn-focus-player-number 1)" in turns
    assert "(set-goal gl-wave-size 200)" in turns
    assert "(up-reset-group c: wave)" in turns


@pytest.mark.parametrize(("number", "foe"), [(3, 5), (4, 2)])
def test_your_allies_against_the_huns_go_for_their_own_foe(number: int, foe: int) -> None:
    text = _script("imperium-romanum-5", number)
    looks = re.findall(r"sn-focus-player-number (\d+)", text)
    assert looks == ["1", str(foe)]  # The later rule holds.
    assert MISSIONS["imperium-romanum-5"].players[number - 1].stances[foe - 1] == 3


def test_nobody_else_has_another_foe_than_the_person() -> None:
    others = {
        (mission, int(number))
        for mission, players in settings.all_settings().items()
        for number, his in players.items()
        if "foe" in his.get("attack", {})
    }
    assert others == {("enemies-of-rome-3", 2), ("imperium-romanum-5", 3), ("imperium-romanum-5", 4)}


def test_persia_goes_to_your_far_camps_before_your_town() -> None:
    text = _script("enemies-of-rome-4", 2)
    places = re.findall(r"\(goal gl-stop \d\)\n=>\n    \(set-goal gl-camp-x (\d+)\)", text)
    assert places == ["77", "71", "36"]


def test_cassivellaunus_waits_until_he_sees_you() -> None:
    (leaves,) = (rule for rule in _rules(_script("ave-caesar-2", 3)) if "up-create-group" in rule)
    assert "(up-compare-goal gl-found-others > 0)" in leaves


@pytest.mark.parametrize(
    ("mission", "number"),
    [("ave-caesar-1", 2), ("ave-caesar-1", 3), ("ave-caesar-1", 4), ("ave-caesar-2", 2), ("imperium-romanum-1", 4)],
)
def test_navies_send_only_warships(mission: str, number: int) -> None:
    (leaves,) = (rule for rule in _rules(_script(mission, number)) if "up-create-group" in rule)
    assert re.findall(r"up-find-local c: (\S+)", leaves) == ["922"]


def test_the_wonder_of_the_huns_comes_at_minute_14() -> None:
    values = settings.numbers("moderate", settings.all_settings()["imperium-romanum-5"]["2"])
    assert values["gl-wonder-latest"] == 14 * 60
    assert "(build 276)" in _script("imperium-romanum-5", 2)


@pytest.mark.parametrize("mission", MISSIONS)
def test_whoever_trains_a_unit_that_a_research_unlocks_researches_it(mission: str) -> None:
    for his in settings.all_settings().get(mission, {}).values():
        wanted = {"Cavalry", "Horse Archer", "Chariot Archer", "Chariot"} & set(his.get("trains", {}))
        assert wanted <= set(his.get("researches", []))
