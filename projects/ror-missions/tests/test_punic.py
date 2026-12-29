"""Reads the scripts and triggers of The First Punic War: what they aim at, who lands, and who stays."""

import pytest
from campaign import Campaign

from ror_missions import settings
from ror_missions.camps import BUILDINGS
from ror_missions.names import object_name
from ror_missions.settings import numbers, rome_id
from ror_missions.shores import beaches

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
    x, y = beaches(original, original.players[number - 1])[0]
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


@pytest.mark.parametrize(("mission", "number"), [("2", 2), ("3", 3)])
def test_the_beaches_are_free_of_all_that_stands_and_there_is_a_second_one(mission: str, number: int) -> None:
    original = MISSIONS[mission]
    found = beaches(original, original.players[number - 1])
    assert len(found) == 2
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    for x, y in found:
        assert original.terrain[y * original.width + x] == 2
        assert not [
            thing
            for thing in things
            if object_name(thing.kind) in BUILDINGS and abs(thing.x - x - 0.5) < 1.5 and abs(thing.y - y - 0.5) < 1.5
        ]
    (first_x, first_y), (other_x, other_y) = found
    assert max(abs(first_x - other_x), abs(first_y - other_y)) >= 10
    text = OURS.script(mission, number)
    assert f"(set-goal gl-beach-x {other_x})" in text


def test_the_guard_of_the_war_chest_of_mylae_never_boards() -> None:
    original, text = MISSIONS["2"], OURS.script("2", 2)
    assert any(object_name(each.kind) == "War Chest" for each in original.players[1].objects)
    assert f"(up-find-local c: {rome_id('War Chest')} c: 1)" in text
    (boards,) = (rule for rule in text.split("(defrule") if "up-create-group 0 0 c: landing)" in rule)
    assert boards.index("up-remove-objects 1 73 g:== gl-guard-mark") < boards.index("up-create-group")


def test_mylae_trains_enough_swordsmen_beside_those_who_cannot_reach_the_ship() -> None:
    original, his = MISSIONS["2"], settings.all_settings()[f"{CAMPAIGN}-2"]["2"]
    island = [
        each for each in original.players[1].objects if object_name(each.kind) == "Short Swordsman" and each.x < 60
    ]
    assert len(island) == 4
    for level in settings.SHARES:
        values = numbers(level, his)
        place = list(his.get("trains", {})).index("Short Swordsman") + 1
        assert values[f"gl-wanted-{place}"] >= len(island) + his.get("guards", 0) + min(values["gl-landing-holds"], 3)
    assert numbers("moderate", his)["gl-wanted-3"] >= len(island) + his.get("guards", 0) + 5


def test_the_romans_of_tunis_have_room_for_their_men_on_hard() -> None:
    his = settings.all_settings()[f"{CAMPAIGN}-3"]["3"]
    values = numbers("hard", his)
    standing = [
        each
        for each in MISSIONS["3"].players[2].objects
        if object_name(each.kind) in {"Fishing Boat", "Trireme", "Catapult Trireme"}
    ]
    ships = [values[f"gl-wanted-{place}"] for place, name in enumerate(his.get("trains", {}), 1) if "Ship" in name]
    taken = values["gl-villagers-wanted"] + len(standing) + sum(ships) + 1
    assert values["gl-landing-holds"] == 5
    assert taken + values["gl-landing-holds"] <= 50
