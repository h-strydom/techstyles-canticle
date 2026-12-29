"""Reads from a built file who stands how to whom: at the start, and what its triggers change later."""

from dataclasses import dataclass
from pathlib import Path
from typing import cast

from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.changes import ALLY, NEUTRAL
from ror_missions.conversion import new_object
from ror_missions.goals import ENEMY
from ror_missions.originals import Original
from ror_missions.written import read_written
from scenarios.library import Trigger, opened

STANCES = {ALLY: "ally", NEUTRAL: "neutral", ENEMY: "enemy"}
YOU = 1
PRIEST = 125  # Of the original.
_OF_A_PLAYER = (ConditionId.PLAYER_DEFEATED, ConditionId.OWN_FEWER_OBJECTS)


@dataclass(frozen=True)
class Built:
    stances: dict[tuple[int, int], int]  # Who, and towards whom.
    wins_with_allies: dict[int, bool]
    later: frozenset[tuple[int, int, int]]  # Who, towards whom, and what a trigger makes of it.
    owners: dict[int, int]  # The player of each object.
    your_kinds: frozenset[int]
    triggers: tuple[Trigger, ...]


def read_built(path: Path) -> Built:
    written = read_written(path)
    scenario = opened(path)  # Keep it: the library forgets a scenario that nobody holds.
    triggers = tuple(cast("list[Trigger]", scenario.trigger_manager.triggers))
    players = range(1, len(written.players) + 1)
    return Built(
        stances={
            (one, other): written.players[one - 1].stances[other - 1]
            for one in players
            for other in players
            if one != other
        },
        wins_with_allies={one: written.players[one - 1].wins_with_allies for one in players},
        later=frozenset(
            (effect.source_player, effect.target_player, effect.diplomacy)
            for trigger in triggers
            for effect in trigger.effects
            if effect.effect_type == EffectId.CHANGE_DIPLOMACY
        ),
        owners={unit.reference_id: owner for owner in players for unit in scenario.unit_manager.units[owner]},
        your_kinds=frozenset(each.kind for each in written.objects if each.owner == YOU),
        triggers=triggers,
    )


def differences(original: Original, built: Built) -> set[str]:
    """Give the lines of alliances.json that the built file asks for."""
    old = {player.number: player for player in original.players}
    found = set[str]()
    for (one, other), stance in built.stances.items():
        before = old[one].stances[other - 1]
        if before != stance:
            found.add(f"{one}>{other} {STANCES[before]} {STANCES[stance]}")
    found |= {f"{one}>{other} later {STANCES[stance]}" for one, other, stance in built.later}
    found |= {
        f"{number} wins with allies {player.wins_with_allies} {built.wins_with_allies[number]}"
        for number, player in old.items()
        if player.wins_with_allies != built.wins_with_allies[number]
    }
    return found


def said(original: Original, line: str) -> str:
    """Name the players of a line."""
    who, _, rest = line.partition(" ")
    one, _, other = who.partition(">")
    names = [f"{original.players[int(n) - 1].name} ({n})" for n in (one, other) if n]
    return f"{' towards '.join(names)}: {rest}"


def _winning(built: Built) -> list[Trigger]:
    return [
        trigger
        for trigger in built.triggers
        if any(e.effect_type == EffectId.DECLARE_VICTORY and e.source_player == YOU for e in trigger.effects)
    ]


def to_defeat(built: Built) -> set[int]:
    """Give the players whose loss a way of yours to win asks for."""
    found = set[int]()
    for trigger in _winning(built):
        for condition in trigger.conditions:
            if condition.condition_type in _OF_A_PLAYER:
                found.add(condition.source_player)
            if condition.condition_type == ConditionId.DESTROY_OBJECT:
                found.add(built.owners.get(condition.unit_object, 0))
    return found - {0, YOU}


def to_win_over(built: Built) -> set[int]:
    """Give the players from whom you can have things only by a Priest, or must take one to win."""
    taken = {
        built.owners.get(condition.unit_object, 0)
        for trigger in _winning(built)
        for condition in trigger.conditions
        if condition.condition_type == ConditionId.CAPTURE_OBJECT
    }
    if built.your_kinds == frozenset({new_object(PRIEST)}):
        taken |= {other for one, other in built.stances if one == YOU}
    return taken - {0, YOU}


def without_a_war(built: Built) -> set[int]:
    """Give those whom you must defeat and can never be at war with."""
    return {
        other
        for other in to_defeat(built)
        if built.stances[YOU, other] != ENEMY and (YOU, other, ENEMY) not in built.later
    }


def cannot_convert(built: Built) -> set[int]:
    return {other for other in to_win_over(built) if built.stances[YOU, other] == ALLY}


def lopsided(built: Built) -> set[tuple[int, int]]:
    return {
        (one, other)
        for (one, other), stance in built.stances.items()
        if one < other
        if stance != built.stances[other, one]
    }
