"""Shared Lore: team bonuses of other civilizations, drawn for a battle that you fight beside an ally."""

import random
from collections.abc import Sequence
from dataclasses import replace

from crucible.battle import Battle
from crucible.civs.load import Catalogue, shipped
from crucible.civs.model import Effect, Piece
from crucible.civs.words import Words
from crucible.field import YOU
from crucible.give.able import why_not
from scenarios.library import Scenario, new_trigger

EFFECT, PERFECT = "lore", "lore_perfect"
_SHOWN_FROM, _SHOWN_FOR = 5, 20  # seconds


def _shared(piece: Piece, version: str) -> tuple[Effect, ...]:
    return tuple(replace(each, team=True) for each in piece.versions[version])


def drawn(
    catalogue: Catalogue, effects: Sequence[Effect], seed: int, civ: str, ally: str
) -> tuple[tuple[Piece, str], ...]:
    """Give the team bonuses and their version, the same for a battle however often it is asked.

    None is that of you or your ally, as both have it already.
    """
    count = int(sum(each.value or 0 for each in effects if each.do == EFFECT))
    if not count or not ally:
        return ()
    version = "perfect" if any(each.do == PERFECT for each in effects) else "normal"
    fit = [
        each
        for _, each in sorted(catalogue.pieces.items())
        if each.slot == "team"
        and each.civ not in (civ, ally)
        and version in each.versions
        and not why_not(catalogue, _shared(each, version))
    ]
    return tuple((each, version) for each in random.Random(f"{seed}:lore").sample(fit, min(count, len(fit))))


def effects(catalogue: Catalogue, mine: Sequence[Effect], seed: int, civ: str, ally: str) -> tuple[Effect, ...]:
    """Give what the drawn team bonuses do, for you and your ally."""
    found = drawn(catalogue, mine, seed, civ, ally)
    return tuple(each for piece, version in found for each in _shared(piece, version))


def add(scenario: Scenario, battle: Battle) -> None:
    """Say at the start which team bonuses were drawn."""
    you = battle.players[0]
    ally = next((each.civ for each in battle.players[1:] if each.team == you.team), "")
    catalogue = shipped()
    found = drawn(catalogue, you.effects, battle.seed, you.civ, ally)
    if not found:
        return
    words = Words(catalogue)
    said = "\n".join(f"{piece.civ}: {words.text(piece, version)}" for piece, version in found)
    trigger = new_trigger(scenario, "Crucible: Shared Lore")
    _ = trigger.new_condition.timer(timer=_SHOWN_FROM)
    _ = trigger.new_effect.display_instructions(
        source_player=YOU, message=f"Shared Lore\n{said}", display_time=_SHOWN_FOR
    )
