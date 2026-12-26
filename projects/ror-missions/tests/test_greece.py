"""Reads the scripts and triggers of Glory of Greece: foes in turn, waiting for a town or a Wonder, and who stays."""

import re

from ror_missions import settings
from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import numbers
from scenarios.library import Scenario, Trigger

CAMPAIGN = "glory-of-greece"
MISSIONS = {
    short_name(mission).removeprefix(f"{CAMPAIGN}-"): load(mission)
    for mission in all_missions(KEPT)
    if short_name(mission).startswith(CAMPAIGN)
}


def _script(mission: str, number: int) -> str:
    return script_for(MISSIONS[mission], f"{CAMPAIGN}-{mission}", number)


def _rules(text: str) -> list[str]:
    return text.split("(defrule")[1:]


def _ended(mission: str) -> tuple[Scenario, dict[int, int]]:
    name, original = f"{CAMPAIGN}-{mission}", MISSIONS[mission]
    scenario, ids = laid_out(original, name)
    end(scenario, original, ids, name, Comfort())
    return scenario, ids


def _sending(scenario: Scenario, number: int) -> list[Trigger]:
    """Give the triggers that send a number to the scripts."""
    return [
        trigger
        for trigger in scenario.trigger_manager.triggers
        if any(effect.ai_script_goal == number for effect in trigger.effects)
    ]


def _picked(number: int, mission: str, size: int) -> tuple[list[float], list[float]]:
    """Play the searches of a first wave on the map. Return how far from the goal those are who leave, and the nearest.

    A search gives at most as many of a class as it asks for, in the order of the map.
    """
    text = _script(mission, number)
    (leaves,) = (rule for rule in _rules(text) if "up-create-group" in rule)
    goal = [_values(text, f"gl-camp-{axis}")[0] for axis in "xy"]
    classes = {906: {"Clubman", "Phalanx"}, 900: {"Bowman", "Improved Bowman"}}
    found: list[float] = []
    every: list[float] = []
    for found_one in re.finditer(r"up-find-local c: (\d+) ([cg]): (\S+?)\)", leaves):
        kind, how, most = (str(found_one[part]) for part in (1, 2, 3))
        his = [
            max(abs(thing.x - goal[0]), abs(thing.y - goal[1]))
            for thing in MISSIONS[mission].players[number - 1].objects
            if object_name(thing.kind) in classes.get(int(kind), set[str]())
        ]
        found += his[: int(most) if how == "c" else size]  # A goal here is the size of the wave.
        every += his
    assert every
    return sorted(found)[:size], sorted(every)[:size]


def _values(text: str, goal: str) -> list[int]:
    return [int(found[1]) for found in re.finditer(rf"set-goal {goal} (\d+)", text)]


def test_the_first_spartan_wave_is_the_nearest_men_of_all() -> None:
    """Cut to the size of the wave class by class, the nearest Phalanxes were left behind."""
    for size in (7, 16):
        picked, nearest = _picked(2, "6", size)
        assert picked == nearest


def test_the_pelasgians_pull_down_the_last_buildings_of_the_achaeans_and_then_turn() -> None:
    text = _script("1", 2)
    first = [rule for rule in _rules(text) if "sn-focus-player-number 4" in rule]
    assert all("up-find-remote c: 903 " in rule and "(goal gl-turned 0)" in rule for rule in first)
    assert first
    scenario, _ = _ended("1")
    by_loss = [each for each in _sending(scenario, 32) if len(each.conditions) > 1]
    (loss,) = by_loss
    assert {each.source_player for each in loss.conditions} == {4}
    assert 4 in {each.object_group for each in loss.conditions}  # Villagers.
    assert 109 in {each.object_list for each in loss.conditions}  # The Town Center.


def test_the_scouts_of_tiryns_leave_first() -> None:
    (leaves,) = (rule for rule in _rules(_script("2", 2)) if "up-create-group" in rule)
    assert re.findall(r"up-find-local c: (\d+)", leaves)[0] == "448"
    (others,) = (rule for rule in _rules(_script("1", 2)) if "up-create-group" in rule)
    assert "up-find-local c: 448 " not in others


def test_you_hear_again_before_the_wonder_of_lydia_wins() -> None:
    scenario, _ = _ended("8")
    (again,) = (each for each in scenario.trigger_manager.triggers if each.name.endswith("wins soon"))
    assert [each.quantity for each in again.conditions] == [800]
    assert [each.source_player for each in again.effects] == [1]


def _aims(text: str) -> list[int]:
    """Give the players whom a script looks at, in the order of its rules, when it picks where a wave goes."""
    return [int(found[1]) for found in re.finditer(r"sn-focus-player-number (\d+)", text)]


def test_everybody_with_a_wish_has_settings() -> None:
    """In Xenophon's March all four Persians are guards, and the game leads them."""
    mine = {name: players for name, players in settings.all_settings().items() if name.startswith(CAMPAIGN)}
    named = {name.rpartition("-")[2]: sorted(int(number) for number in players) for name, players in mine.items()}
    assert named == {"1": [2, 3, 4], "2": [2], "3": [2, 3], "4": [2], "5": [2, 3], "6": [2, 3], "8": [2, 3, 4]}
    assert set(MISSIONS) - set(named) == {"7"}


def test_the_pelasgians_fight_the_achaeans_before_the_person() -> None:
    text = _script("1", 2)
    assert _aims(text) == [1, 4, 1, 1, 1]  # The start, then the Achaeans, then the person.
    (second,) = (rule for rule in _rules(text) if "gl-found-others < 1" in rule)
    assert "sn-focus-player-number 1" in second
    assert "(set-goal gl-camp-x 83)" in text  # The town of the Achaeans, until a trigger says that it is gone.
    (fallen,) = (rule for rule in _rules(text) if "event-detected trigger 32" in rule)
    assert "(set-goal gl-camp-x 12)" in fallen
    scenario, _ = _ended("1")
    (told,) = (each for each in _sending(scenario, 32) if len(each.conditions) == 1)
    assert [each.source_player for each in told.conditions] == [4]


def test_the_achaeans_go_for_whoever_is_nearest() -> None:
    """One group of all three, so no rule asks whether one was seen already."""
    text = _script("1", 4)
    assert _aims(text) == [1, 1, 2, 3, 1]
    assert "gl-found-others < 1" not in text


def test_nothing_leaves_before_the_person_has_a_town() -> None:
    text = _script("3", 2)
    (leaves,) = (rule for rule in _rules(text) if "up-create-group" in rule)
    assert "(goal gl-begin 1)" in leaves
    assert "(event-detected trigger 12)" in text
    assert "(set-goal gl-camp-x 11)" in text
    scenario, _ = _ended("3")
    told = _sending(scenario, 12)
    assert {each.source_player for trigger in told for each in trigger.conditions} == {1}
    assert 109 in {each.object_list for trigger in told for each in trigger.conditions}


def test_the_persians_build_their_wonder_when_the_one_of_lydia_has_fallen() -> None:
    text = _script("8", 4)
    assert "(event-detected trigger 24)" in text
    (builds,) = (rule for rule in _rules(text) if "(build 276)" in rule)
    assert "(goal gl-wonder-told 1)" in builds
    (done,) = (rule for rule in _rules(text) if "(up-compare-goal gl-wonders >= 1)" in rule)
    assert "(set-goal gl-wonder-told 0)" in done  # When the player destroys it, no second one comes.
    levels = [numbers(level, settings.all_settings()[f"{CAMPAIGN}-8"]["4"]) for level in settings.SHARES]
    assert [each["gl-wonder-wait"] for each in levels] == [270, 180, 135]
    scenario, _ = _ended("8")
    triggers = _sending(scenario, 24)
    assert [(each.source_player, trigger.enabled) for trigger in triggers for each in trigger.conditions] == [(2, True)]


def test_eber_nari_waits_for_the_wonder_of_the_persians_which_does_not_stand_yet() -> None:
    scenario, _ = _ended("8")
    triggers = scenario.trigger_manager.triggers
    gone, beaten = _sending(scenario, 23)
    assert not gone.enabled  # Without a Wonder at the start, that would be true at once.
    (begun,) = (each for each in triggers if any(one.trigger_id == gone.trigger_id for one in each.effects))
    assert [each.source_player for each in begun.conditions] == [4]
    assert [each.source_player for each in beaten.conditions] == [4, 2]  # And Lydia's Wonder is gone.


def test_the_spartans_send_the_camp_that_is_nearest_to_athens_first() -> None:
    (leaves,) = (rule for rule in _rules(_script("6", 2)) if "up-create-group" in rule)
    assert leaves.index("up-clean-search 1 ") < leaves.index("up-create-group")
    assert "up-clean-search" not in "".join(rule for rule in _rules(_script("5", 2)) if "up-create-group" in rule)


def test_the_thebans_go_to_war_when_the_person_takes_an_artifact() -> None:
    scenario, ids = _ended("6")
    artifacts = {ids[thing.id] for thing in MISSIONS["6"].neutral if object_name(thing.kind) == "Artifact"}
    taken = [each for each in scenario.trigger_manager.triggers if each.name.startswith("you take what")]
    assert {one.unit_object for each in taken for one in each.conditions} == artifacts
    assert len(artifacts) == 4


def test_tiryns_helps_as_far_as_its_houses_at_the_ruins() -> None:
    assert "(set-strategic-number sn-enemy-sighted-response-distance 40)" in _script("2", 2)


def test_the_spartan_navy_trains_triremes() -> None:
    assert "(train 442)" in _script("6", 3)


def test_the_pirates_look_for_boats_and_never_leave_by_land() -> None:
    (leaves,) = (rule for rule in _rules(_script("5", 3)) if "up-create-group" in rule)
    assert re.findall(r"up-find-local c: (\S+)", leaves) == ["922"]
