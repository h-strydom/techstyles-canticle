"""Reads the scripts and triggers of The First Punic War: what they aim at, who lands, and who stays."""

import pytest
from campaign import Campaign

from ror_missions import settings
from ror_missions.shores import beach

CAMPAIGN = "the-first-punic-war"
OURS = Campaign(CAMPAIGN)
MISSIONS = OURS.missions


def test_everybody_who_wants_something_has_settings_and_the_consuls_guard_has_none() -> None:
    mine = {name: players for name, players in settings.all_settings().items() if name.startswith(CAMPAIGN)}
    named = {name.rpartition("-")[2]: sorted(int(number) for number in players) for name, players in mine.items()}
    assert named == {"1": [2, 3], "2": [2, 3], "3": [2, 3]}
    orders = [each for each in OURS.ended("3").trigger_manager.triggers if each.name.endswith("stands guard")]
    assert [each.effects[0].source_player for each in orders] == [4]


@pytest.mark.parametrize("number", [2, 3])
def test_both_romans_of_agrigentum_aim_at_your_government_center(number: int) -> None:
    text = OURS.script("1", number)
    assert "up-find-remote c: building-class" not in text
    assert "(up-find-remote c: 209 c: 40)" in text
    assert "(set-goal gl-camp-x 86)" in text


def test_the_romans_of_mylae_and_of_tunis_land_and_nobody_else() -> None:
    lands = {
        (mission, player.number)
        for mission, original in MISSIONS.items()
        for player in original.players[1:]
        if "gl-landing-step" in OURS.script(mission, player.number)
    }
    assert lands == {("2", 2), ("3", 3)}


@pytest.mark.parametrize(("mission", "number"), [("2", 2), ("3", 3)])
def test_whoever_lands_has_a_transport_and_a_beach(mission: str, number: int) -> None:
    original = MISSIONS[mission]
    x, y = beach(original, original.players[number - 1])
    assert original.terrain[y * original.width + x] == 2
    assert f"(set-goal gl-beach-x {x})" in OURS.script(mission, number)
    trains = settings.all_settings()[f"{CAMPAIGN}-{mission}"][str(number)].get("trains", {})
    assert trains.get("Light Transport") == 1


def test_tunis_is_won_by_the_two_wonders_while_romans_live() -> None:
    wins = [
        each
        for each in OURS.ended("3").trigger_manager.triggers
        if any(effect.source_player == 1 for effect in each.effects if effect.effect_type == 13)
    ]
    assert wins
    assert all("is defeated" not in each.name for each in wins)
