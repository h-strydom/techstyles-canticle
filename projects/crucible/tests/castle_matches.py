"""Makes up what the game would write for a castle match."""

import struct
from collections.abc import Callable

from crucible.bench.castle import BY_ITSELF, NOTHING, TAKEN, CastlePlan
from crucible.bench.castle_script import FIELDS, slots

_PLAIN, _ELITE = 100.0, 150.0
_NONE = -1.0

type Otherwise = Callable[[str, int, str, float], float]  # role, stage, field and what a working game reads


def working(role: str, stage: int, field: str) -> float:
    """Give what a game in which everything works reads."""
    age = 2.0 if stage <= 2 else 3.0
    if field == "age":
        return age
    # Seen in the game: the orders say yes to everybody, also when nothing comes of them.
    if field in ("trained", "ordered"):
        return 1.0 if field == "trained" else float(stage >= 4)
    if role == NOTHING:
        return 0.0
    if field.startswith("form_"):
        return _ELITE if field == "form_hp" else 0.0  # what the player's own Elite unit would have
    if role == TAKEN:
        return _NONE if field in ("state", "object", "hp", "melee", "pierce", "range") else 0.0
    upgraded = stage >= (3 if role == BY_ITSELF else 4)
    values = {
        "available": 1.0,
        "state": 0.0 if stage == 1 else 1.0 if stage < 4 else 3.0,
        "count": float((stage > 1) + (stage == 5)),
        "object": 41.0,
        "hp": _NONE if stage == 1 else _ELITE if upgraded else _PLAIN,
    }
    return values.get(field, 0.0)


def _plainly(age: int, stage: int, field: str) -> float:
    """Give what is read of a unit without an Elite form, which comes with the age of its own civilization."""
    now = {6: 0, 7: 1, 1: 2, 2: 2}.get(stage, 3)
    if field == "age":
        return float(now)
    if field == "available":
        return float(now >= age)
    return float((stage == 2 and age <= 2) + 2 * (stage == 5))


def played(found: CastlePlan, change: Otherwise | None = None) -> bytes:
    """Write the result file of a match. `change` makes the game read something else."""
    parts = [struct.pack("<3i", 7342, 1, found.mark)]
    plain = not any(unit.research for unit in found.units)
    for stage in (6, 7, 1, 2, 3, 4, 5) if plain else range(1, 6):
        for n, (holder, unit, _) in enumerate(slots(found)):
            for place, field in enumerate(FIELDS):
                value = working(holder.role, stage, field)
                if plain and holder.role != NOTHING and field in ("available", "count", "age"):
                    value = _plainly(unit.age, stage, field)
                if change:
                    value = change(holder.role, stage, field, value)
                parts.append(struct.pack("<iif", n * len(FIELDS) + place, stage, value))
        parts.append(struct.pack("<iif", -1, stage, 0.0))
    return b"".join(parts)
