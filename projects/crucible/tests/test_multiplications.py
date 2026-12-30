"""A multiplication of what a player has none of does nothing, and yet raises the pay."""

from crucible.civs.load import load
from crucible.civs.model import Effect
from crucible.give.commands import UndeliverableError, commands
from crucible.give.model import Change
from crucible.melee import pool

# The player resources that have a value without any bonus: food in a Farm, and gold a minute from a Relic.
# The bonus to the population limit (32) is 0 for all but Goths. https://ugc.aoe2.rocks/general/resources/resources/
HAS_A_VALUE = {36, 191}
# Attributes that most things have none of, with the targets that have one.
MOSTLY_NONE = {"blast_width": {"@demolition_ships"}, "garrison": {"Transport Ship"}}


def every_effect() -> list[tuple[str, Effect]]:
    modifiers = [(each.id, effect) for each in pool.load().modifiers for effect in each.effects]
    pieces = [
        (f"{piece.key} {version}", effect)
        for piece in load().pieces.values()
        for version, effects in piece.versions.items()
        for effect in effects
    ]
    return [*modifiers, *pieces]


def test_no_player_resource_that_is_nothing_gets_multiplied() -> None:
    catalogue = load()
    wrong: list[str] = []
    for name, effect in every_effect():
        try:
            given = commands(catalogue, effect)
        except (UndeliverableError, KeyError):
            continue
        wrong += [
            name
            for each in given
            if isinstance(each, Change) and each.effect == "cMulResource" and each.target not in HAS_A_VALUE
        ]
    assert not wrong


def test_no_attribute_that_is_nothing_gets_multiplied() -> None:
    wrong = [
        name
        for name, effect in every_effect()
        if effect.do in ("times", "faster")
        and effect.stat in MOSTLY_NONE
        and not set(effect.on) <= MOSTLY_NONE[effect.stat]
    ]
    assert not wrong
