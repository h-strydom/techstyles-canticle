"""In The Canyon of Death alone, your Horse Archers and Composite Bowmen do more to every building (comfort.md)."""

from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.comfort import Comfort, switched_on
from ror_missions.ending import end
from ror_missions.goals import you
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.settings import rome_id
from ror_missions.suite.besieged import ENTRY
from ror_missions.suite.maps import built
from scenarios.library import Scenario, blank

MISSION = "yamato-5"
ATTACK, ADD_ATTACK_TYPE = 9, 161
# The armour by class of each, as the game's data has it. Classes 3 and 4 are those of every unit, and are left out.
ARMOUR = {
    "House": {11: 0},
    "Town Center": {11: 0},
    "Small Wall": {11: 0, 13: 0, 22: 0},
    "Medium Wall": {11: 0, 13: 0, 22: 0},
    "Fortified Wall": {11: 0, 13: 0, 22: 0},
    "Watch Tower": {11: 90, 13: 0, 21: 0},
    "Sentry Tower": {11: 90, 13: 0, 21: 0},
    "Guard Tower": {11: 90, 13: 0, 21: 0},
    "Ballista Tower": {11: 90, 13: 0, 21: 0},
    "Wonder": {11: 0},
    "Dock": {11: 0},
    "Clubman": {},
    "Scout Ship": {},
}


def _ended(comfort: Comfort) -> tuple[Scenario, int]:
    (found,) = (each for each in all_missions(KEPT) if short_name(each) == MISSION)
    original, scenario = wanted(load(found), MISSION, comfort), blank()
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    _ = end(scenario, original, {thing.id: thing.id for thing in things}, MISSION, comfort)
    return scenario, you(original).number


def test_the_canyon_of_death_alone_has_it() -> None:
    with_it: list[str] = []
    for mission in all_missions(KEPT):
        name, original, scenario = short_name(mission), load(mission), blank()
        asked = wanted(original, name, switched_on())
        things = [*asked.neutral, *(thing for player in asked.players for thing in player.objects)]
        _ = end(scenario, original, {thing.id: thing.id for thing in things}, name, switched_on())
        if _attacks(scenario):
            with_it.append(name)
    assert with_it == ["yamato-5"]


def _attacks(scenario: Scenario) -> dict[tuple[int, int], dict[int, int]]:
    """Play what the triggers give to each kind of each player. A class that was not added first takes nothing."""
    found: dict[tuple[int, int], dict[int, int]] = {}
    for trigger in scenario.trigger_manager.triggers:
        for effect in trigger.effects:
            if effect.effect_type != EffectId.MODIFY_ATTRIBUTE:
                continue
            his = (effect.source_player, effect.object_list_unit_id)
            if effect.object_attributes == ADD_ATTACK_TYPE:
                _ = found.setdefault(his, {}).setdefault(int(effect.quantity), 0)
            elif effect.object_attributes == ATTACK and effect.armour_attack_class in found.get(his, {}):
                found[his][effect.armour_attack_class] = effect.armour_attack_quantity
    return found


def _more(attacks: dict[int, int], building: str) -> float:
    """What one arrow does more: for each class that both have, the attack above the armour.

    Of an arrow against a building Return of Rome takes only a fifth. That is not in its data. It was measured in
    version 1107 (tries.md, try 113).
    """
    found = sum(max(0, value - ARMOUR[building][each]) for each, value in attacks.items() if each in ARMOUR[building])
    return found / 5


def test_each_of_your_shooters_does_five_more_to_every_building_and_nothing_to_others() -> None:
    scenario, person = _ended(switched_on())
    attacks = _attacks(scenario)
    assert {player for player, _ in attacks} == {person}
    for name in ("Composite Bowman", "Horse Archer", "Heavy Horse Archer", "Improved Bowman"):
        more = {building: _more(attacks[person, rome_id(name)], building) for building in ARMOUR}
        assert more == {building: 0 if building in ("Clubman", "Scout Ship") else 5 for building in ARMOUR}, name


def test_an_improved_bowman_gets_it_only_after_the_composite_bow() -> None:
    scenario, _ = _ended(switched_on())
    improved = rome_id("Improved Bowman")
    asked = [
        [condition.technology for condition in trigger.conditions]
        for trigger in scenario.trigger_manager.triggers
        if any(effect.object_list_unit_id == improved for effect in trigger.effects)
    ]
    assert asked == [[57]]  # The technology Composite Bow.


def test_the_original_keeps_its_arrows() -> None:
    scenario, _ = _ended(Comfort())
    assert not _attacks(scenario)


def test_the_map_to_look_at_has_it() -> None:
    assert _attacks(built([ENTRY]).scenario)[1, rome_id("Horse Archer")]


def test_the_soldier_of_the_map_cannot_walk_out_of_the_count() -> None:
    scenario = built([ENTRY]).scenario
    (man,) = (each for each in scenario.unit_manager.get_all_units() if each.unit_const == rome_id("Clubman"))
    size = scenario.map_manager.map_size
    around = {
        scenario.map_manager.terrain[(int(man.y) + down) * size + int(man.x) + right].terrain_id
        for down in (-1, 0, 1)
        for right in (-1, 0, 1)
        if down or right
    }
    assert around == {1}  # Water.
