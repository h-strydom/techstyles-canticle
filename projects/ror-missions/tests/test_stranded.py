"""Without a Transport a mission that needs one is lost, but only where nothing can win any more (stranded.py).

The triggers are played on a made-up state: what is dead, and where what you hold stands.
"""

from dataclasses import dataclass
from functools import lru_cache
from typing import cast

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.objects.data_objects.condition import (  # pyright: ignore[reportMissingTypeStubs] it has none
    Condition,
)
from AoE2ScenarioParser.objects.data_objects.effect import Effect  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.changes import found_later
from ror_missions.comfort import switched_on
from ror_missions.conversion import new_object
from ror_missions.ending import end
from ror_missions.goals import you
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import _tell, short_name, wanted  # pyright: ignore[reportPrivateUsage] the texts alone
from ror_missions.names import object_name
from ror_missions.original_files import kept_texts
from ror_missions.originals import Object
from ror_missions.seeing import CIVILIAN, MILITARY, PRIEST_GROUP
from scenarios.library import Scenario, Trigger, blank

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
STRANDED = ["yamato-1", "yamato-2", "yamato-3", "yamato-5", "ave-caesar-2"]
LOST = "You have no Transport left. The mission is lost."
ONLY_SAID = "You have no Transport left."


@dataclass(frozen=True)
class _Stands:
    kind: int  # Of Return of Rome.
    name: str
    x: float
    y: float
    number: int


@dataclass
class _State:
    dead: set[int]
    yours: list[_Stands]
    lies: dict[int, tuple[float, float]]  # Where each thing is, by its number.


@lru_cache
def _built(name: str) -> Scenario:
    original = load(MISSIONS[name])
    made = wanted(original, name, switched_on())
    things = [*made.neutral, *(thing for player in made.players for thing in player.objects)]
    scenario = blank()
    reader = end(scenario, original, {thing.id: thing.id for thing in things}, name, switched_on())
    _tell(scenario, original, kept_texts(KEPT), name, reader)
    return scenario


def _objects(name: str) -> tuple[list[Object], list[Object]]:
    original = load(MISSIONS[name])
    return list(you(original).objects), list(original.neutral)


def _stands(thing: Object) -> _Stands:
    return _Stands(new_object(thing.kind), object_name(thing.kind), thing.x, thing.y, thing.id)


def _start(name: str, *without: str) -> _State:
    """Take the start of a mission, with everything dead whose name holds one of `without`."""
    mine, nobody = _objects(name)
    waiting = found_later(load(MISSIONS[name]), name)
    dead = {t.id for t in (*mine, *nobody) if any(word in object_name(t.kind) for word in without)}
    yours = [_stands(t) for t in mine if t not in waiting and t.id not in dead and object_name(t.kind) != "Flag"]
    return _State(dead, yours, {t.id: (t.x, t.y) for t in (*mine, *nobody)})


def _inside(x: float, y: float, c: Condition) -> bool:
    return c.area_x1 <= int(x) <= c.area_x2 and c.area_y1 <= int(y) <= c.area_y2


def _is(thing: _Stands, c: Condition) -> bool:
    if c.object_list != -1:
        return thing.kind == c.object_list
    if c.object_group == PRIEST_GROUP:
        return "Priest" in thing.name
    assert c.object_type in {CIVILIAN, MILITARY}
    return "Priest" not in thing.name and (thing.name == "Villager") == (c.object_type == CIVILIAN)


def _holds(c: Condition, state: _State) -> bool:
    match c.condition_type:
        case ConditionId.DESTROY_OBJECT:
            return c.unit_object in state.dead
        case ConditionId.OWN_FEWER_OBJECTS:
            count = sum(_is(t, c) and _inside(t.x, t.y, c) for t in state.yours)
            return count <= c.quantity
        case ConditionId.BRING_OBJECT_TO_AREA:
            return _inside(*state.lies[c.unit_object], c)
        case ConditionId.TIMER:
            return True
        case other:
            raise AssertionError(f"a condition that this test cannot play: {other}")


def _effects(trigger: Trigger, kind: int) -> list[Effect]:
    return [each for each in trigger.effects if each.effect_type == kind]


def _triggers(name: str) -> list[Trigger]:
    return cast("list[Trigger]", _built(name).trigger_manager.triggers)


def _said(name: str, state: _State) -> list[str]:
    """Play the triggers that speak of a lost Transport, and give what they say."""
    triggers = _triggers(name)
    ours = [t for t in triggers if "no Transport" in t.name]
    by_id = {t.trigger_id: t for t in triggers}
    on = {t.trigger_id for t in ours if t.enabled}
    done, said = set[int](), list[str]()
    while ready := [i for i in sorted(on - done) if all(_holds(c, state) for c in by_id[i].conditions)]:
        first = ready[0]
        done.add(first)
        for effect in by_id[first].effects:
            if effect.effect_type == EffectId.ACTIVATE_TRIGGER:
                on.add(effect.trigger_id)
            elif effect.effect_type == EffectId.DEACTIVATE_TRIGGER:
                done.add(effect.trigger_id)
            elif effect.effect_type == EffectId.DISPLAY_INSTRUCTIONS:
                said.append(effect.message)
    return said


def _stranded(name: str) -> _State:
    """Every Transport is gone, every ship of war and every Priest who could bring you one, and you never left home."""
    state = _start(name, "Transport", "Galley", "Trireme", "Juggernaught", "Scout Ship")
    if name == "ave-caesar-2":
        return _start(name, "Transport", "Galley", "Trireme", "Juggernaught", "Scout Ship", "Priest")
    return state


@pytest.mark.parametrize("name", STRANDED)
def test_without_a_way_over_the_sea_the_mission_is_lost(name: str) -> None:
    assert _said(name, _stranded(name)) == [LOST]


@pytest.mark.parametrize("name", STRANDED)
def test_with_a_transport_nothing_is_said(name: str) -> None:
    state = _stranded(name)
    mine, nobody = _objects(name)
    state.dead.remove(next(t.id for t in (*mine, *nobody) if "Transport" in object_name(t.kind)))
    assert _said(name, state) == []


@pytest.mark.parametrize("name", ["yamato-1", "yamato-2", "yamato-3", "ave-caesar-2"])
def test_who_is_already_across_does_not_lose(name: str) -> None:
    state = _stranded(name)
    across = {"yamato-1": [(53, 12)], "yamato-3": [], "ave-caesar-2": [(95, 52)]}
    across["yamato-2"] = [(85, 18), (44, 12), (25, 6), (22, 63), (46, 76)]
    if name == "yamato-3":  # The War Chest has crossed. Who still has to cross is not sure, so it is only said.
        chest = next(t.id for t in _objects(name)[1] if object_name(t.kind) == "War Chest")
        state.lies[chest] = (93, 85)
    state.yours += [_Stands(-1, "Legion", x, y, -1) for x, y in across[name]]
    assert _said(name, state) == [ONLY_SAID]


def test_a_priest_who_has_not_joined_does_not_keep_the_assassins_going() -> None:
    """One stands on the chieftain's island. Without the Transport nobody can come to him."""
    assert _said("yamato-1", _start("yamato-1", "Transport")) == [LOST]


def test_a_priest_who_has_joined_over_there_keeps_the_assassins_going() -> None:
    state = _start("yamato-1", "Transport")
    state.yours.append(_Stands(-1, "Priest", 12, 6, -1))
    assert _said("yamato-1", state) == [ONLY_SAID]


def test_an_artifact_that_has_crossed_is_not_stranded() -> None:
    state = _stranded("yamato-5")
    artifact = next(t.id for t in _objects("yamato-5")[1] if object_name(t.kind) == "Artifact")
    state.lies[artifact] = (3, 39)
    assert _said("yamato-5", state) == []


@pytest.mark.parametrize(("name", "alive"), [("yamato-2", "Galley"), ("ave-caesar-2", "Priest")])
def test_where_it_is_not_sure_it_is_only_said(name: str, alive: str) -> None:
    state = _stranded(name)
    mine, _ = _objects(name)
    state.dead -= {t.id for t in mine if alive in object_name(t.kind)}
    if name == "yamato-2":  # One Artifact lies too far from the water for a ship.
        state.yours.append(_Stands(-1, "Legion", 46, 76, -1))
    assert _said(name, state) == [ONLY_SAID]


@pytest.mark.parametrize("name", STRANDED)
def test_the_loss_is_read_before_the_end_and_nobody_wins_meanwhile(name: str) -> None:
    triggers = _triggers(name)
    told = [t for t in triggers if LOST in [e.message for e in _effects(t, EffectId.DISPLAY_INSTRUCTIONS)]]
    wins = {t.trigger_id for t in triggers if 1 in [e.source_player for e in _effects(t, EffectId.DECLARE_VICTORY)]}
    assert told
    for lost in told:
        assert not _effects(lost, EffectId.DECLARE_VICTORY)
        assert wins <= {e.trigger_id for e in _effects(lost, EffectId.DEACTIVATE_TRIGGER)}
