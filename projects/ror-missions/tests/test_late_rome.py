"""Reads the scripts and triggers of Ave Caesar, Imperium Romanum and Enemies of Rome."""

import re
from pathlib import Path

import pytest
from campaign import Campaign, goal_values, rules_of
from mission_reading import picking

from ror_missions import settings
from ror_missions.changes import guards, still
from scenarios.library import Scenario

CAMPAIGNS = ("ave-caesar", "imperium-romanum", "enemies-of-rome")
OURS = {name: Campaign(name) for name in CAMPAIGNS}
MISSIONS = {f"{name}-{place}": original for name, his in OURS.items() for place, original in his.missions.items()}
# Who has no script and no stance, because nothing of his can do anything: an empty city, and two allies who only wait.
IDLE = {"imperium-romanum-2": {2}, "imperium-romanum-3": {5}, "enemies-of-rome-2": {5}}


def _script(mission: str, number: int) -> str:
    campaign, _, place = mission.rpartition("-")
    return OURS[campaign].script(place, number)


def _ended(mission: str) -> Scenario:
    campaign, _, place = mission.rpartition("-")
    return OURS[campaign].ended(place)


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
    stops = [rule for rule in rules_of(text) if re.search(r"\(goal gl-stop \d\)", rule)]
    new, onward = stops[:7], stops[7:]
    assert len(onward) == 7
    assert all("(goal gl-stopped 0)" in rule for rule in new)  # A new wave counts once.
    assert all("(goal gl-struck 0)" in rule for rule in stops)  # No more stops when everybody is after the person.


@pytest.mark.parametrize("mission", ["enemies-of-rome-3", "enemies-of-rome-4"])
def test_a_wave_that_sees_nobody_at_its_place_goes_on_to_the_next(mission: str) -> None:
    """In the game the first two stood at the first place for good, and nobody saw the second one."""
    waits = [rule for rule in rules_of(_script(mission, 2)) if "gl-waited >= 4" in rule]
    assert "(up-modify-goal gl-stop c:+ 1)" in waits[0]
    assert "(set-goal gl-stop 1)" in waits[1]  # After the last place comes the first.
    assert "(up-copy-point gl-goal-x gl-camp-x)" in waits[-1]
    for rule in waits:
        assert "(goal gl-order 1)" in rule
        assert "(up-compare-goal gl-found-others < 1)" in rule  # Whoever sees somebody fights.


@pytest.mark.parametrize("mission", ["enemies-of-rome-3", "enemies-of-rome-4"])
def test_every_goal_that_is_compared_with_0_is_set_to_0_at_the_start(mission: str) -> None:
    """A goal begins with -1. In the game nobody turned on the person, because the script waited for a 0."""
    text = _script(mission, 2)
    begins = "".join(rule for rule in rules_of(text) if "(true)" in rule and "(disable-self)" in rule)
    waits = set(re.findall(r"\(goal (gl-(?:stop\w*|struck)) 0\)", text)) | {"gl-stop"}  # The one that counts.
    assert len(waits) >= 2
    for goal in waits:
        assert f"(set-goal {goal} 0)" in begins


@pytest.mark.parametrize("mission", ["enemies-of-rome-3", "enemies-of-rome-4"])
def test_crassus_and_persia_go_for_towers_too(mission: str) -> None:
    """A tower is no building to a search. No document of these two names walls."""
    text = _script(mission, 2)
    assert "(up-find-remote c: 952 c: 40)" in text
    assert "(up-find-remote c: 927 c: 40)" not in text  # The targets. Whoever is walled in looks for less.


def test_the_document_of_persia_tells_its_round() -> None:
    (document,) = (Path(__file__).parents[1] / "rules" / "enemies-of-rome").glob("4-*.md")
    tour = settings.all_settings()["enemies-of-rome-4"]["2"].get("attack", {}).get("tour", [])
    round_ = ", then ".join(f"at ({x}, {y})" for x, y in tour)
    assert round_ in document.read_text(encoding="utf-8")


def test_all_of_crassus_turns_on_the_person_when_he_is_hit() -> None:
    (turns,) = (rule for rule in rules_of(_script("enemies-of-rome-3", 2)) if "(set-goal gl-struck 1)" in rule)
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
        if mission.startswith(CAMPAIGNS)
        for number, his in players.items()
        if "foe" in his
    }
    assert others == {("enemies-of-rome-3", 2), ("imperium-romanum-5", 3), ("imperium-romanum-5", 4)}


def test_persia_goes_to_your_far_camps_before_your_town() -> None:
    text = _script("enemies-of-rome-4", 2)
    places = re.findall(r"\(goal gl-stop \d\)\n=>\n    \(set-goal gl-camp-x (\d+)\)", text)
    assert places == ["77", "71", "36"] * 2  # For a new wave, and for one that goes on.


def test_cassivellaunus_waits_until_he_sees_you() -> None:
    his = rules_of(_script("ave-caesar-2", 3))
    (leaves,) = (rule for rule in his if "up-create-group 0 0 c: wave" in rule and "gl-quit" not in rule)
    assert "(goal gl-seen 1)" in leaves
    (saw,) = (rule for rule in his if "(set-goal gl-seen 1)" in rule)
    assert "(up-compare-goal gl-found-others > 0)" in saw


@pytest.mark.parametrize(
    ("mission", "number"),
    [("ave-caesar-1", 2), ("ave-caesar-1", 3), ("ave-caesar-1", 4), ("ave-caesar-2", 2), ("imperium-romanum-1", 4)],
)
def test_navies_send_only_warships(mission: str, number: int) -> None:
    (leaves,) = (
        rule
        for rule in rules_of(_script(mission, number))
        if "up-create-group 0 0 c: wave" in rule and "gl-quit" not in rule
    )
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


def test_the_pirate_fleets_sail_to_your_town() -> None:
    for number in (2, 3, 4):
        text = _script("ave-caesar-1", number)
        x, y = (goal_values(text, f"gl-camp-{axis}")[0] for axis in "xy")
        assert max(abs(x - 188), abs(y - 31)) <= 15, (number, x, y)


@pytest.mark.parametrize(
    ("mission", "number"),
    [
        ("ave-caesar-1", 3),
        ("imperium-romanum-1", 2),
        ("imperium-romanum-1", 4),
        ("imperium-romanum-2", 4),
        ("imperium-romanum-4", 2),
    ],
)
def test_who_lands(mission: str, number: int) -> None:
    assert "gl-landing-step" in _script(mission, number)
    assert settings.all_settings()[mission][str(number)].get("trains", {}).get("Light Transport") == 1


@pytest.mark.parametrize(
    ("mission", "number", "place"),
    [("ave-caesar-1", 3, (188, 31)), ("imperium-romanum-2", 4, (17, 138)), ("imperium-romanum-4", 2, (89, 136))],
)
def test_they_land_beside_what_they_want(mission: str, number: int, place: tuple[int, int]) -> None:
    text = _script(mission, number)
    assert f"(set-goal gl-inland-x {place[0]})" in text
    assert f"(set-goal gl-inland-y {place[1]})" in text


def test_larissa_comes_with_ballistas_and_priests() -> None:
    text = _script("enemies-of-rome-2", 2)
    leaves = picking(text)
    assert "up-find-local c: 913 " in leaves  # Siege weapons.
    assert "up-find-local c: 918 " in leaves  # Priests.
    assert "(research 58)" in text


def test_the_persian_raiders_chase_the_tribute() -> None:
    text = _script("imperium-romanum-3", 4)
    (leaves,) = (rule for rule in rules_of(text) if "up-create-group 0 0 c: wave" in rule and "gl-quit" not in rule)
    assert "(goal gl-called 1)" in leaves
    scenario = _ended("imperium-romanum-3")
    told = [each for each in scenario.trigger_manager.triggers if each.name.startswith("Persian Raiders (4) hears")]
    assert len({trigger.conditions[0].unit_object for trigger in told}) == 3


def test_the_cretans_research_their_war_galleys() -> None:
    assert "(research 5)" in _script("ave-caesar-1", 3)


def test_antony_keeps_his_two_opening_groups_for_the_second_minute() -> None:
    """They stand near your camp, where he lands later. Nobody is ashore before his ship has sailed."""
    text = _script("imperium-romanum-1", 2)
    assert goal_values(text, "gl-wave-size")[:3] == [8, 8, 8]
    assert "(set-goal gl-ashore 0)" in text
    sails = [rule for rule in rules_of(text) if "(set-goal gl-landing-step 4)" in rule]
    assert len(sails) == 2  # As soon as all are aboard, and at the latest when his patience ends.
    assert all("(set-goal gl-ashore landing-inland)" in rule for rule in sails)
    (charges,) = (rule for rule in rules_of(text) if "up-target-point gl-inland-x" in rule and "gl-ashore" in rule)
    assert "(up-compare-goal gl-ashore > 0)" in charges
    picks = [rule for rule in rules_of(text) if "up-set-target-point gl-shore-x" in rule]
    assert picks
    assert all("g:< gl-ashore" in rule for rule in picks)
