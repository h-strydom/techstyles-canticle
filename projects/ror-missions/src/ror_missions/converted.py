"""Saves a mission as a scenario of Return of Rome, and compares what was saved with the original."""

from pathlib import Path

from ror_missions.campaigns import Mission
from ror_missions.changes import counts_wonders_itself
from ror_missions.comfort import Comfort
from ror_missions.compare import NO_VICTORY, WONDERS_COUNT, compare
from ror_missions.cursor import UnreadableError
from ror_missions.kept import load
from ror_missions.layout import ENDING, convert, short_name, triggers_of, wanted
from ror_missions.written import read_written


def compared(mission: Mission, folder: Path, comfort: Comfort, texts: dict[int, str]) -> str:
    """Compare one mission, and keep the list of its differences beside the scenario."""
    name = short_name(mission)
    path = folder / f"{name}{ENDING}"
    original = load(mission)
    asked = wanted(original, name, comfort)
    victory = WONDERS_COUNT if counts_wonders_itself(name) else NO_VICTORY
    found = compare(asked, read_written(path), triggers_of(original, name, comfort, texts), victory)
    lines = [f"exception: {count} x {change}" for change, count in sorted(found.left_out.items())]
    lines += [f"substitute: {count} x {change}" for change, count in sorted(found.substitutes.items())]
    lines += [f"note: {note}" for note in found.notes]
    lines += [
        f"comfort: player {new.number} has a population limit of {new.population}, and not {old.population}"
        for old, new in zip(original.players, asked.players, strict=True)
        if old.population != new.population
    ]
    lines += [
        f"change: player {old.number} {what}"
        for old, new in zip(original.players, asked.players, strict=True)
        for what, differs in (
            (f"sees the others as {new.stances}, and not {old.stances}", old.stances != new.stances),
            (
                f"goes without {', '.join(new.switched_off[len(old.switched_off) :])}",
                old.switched_off != new.switched_off,
            ),
        )
        if differs
    ]
    if damage := comfort.against_buildings.get(name, 0):
        lines.append(f"comfort: your mounted and composite archers do {damage} more to buildings")
    if name in comfort.conquest:
        lines.append(f"comfort: the defeat of the players {comfort.conquest[name]} wins")
    _ = path.with_suffix(".differences.txt").write_text("\n".join([*lines, *found.wrong, ""]), encoding="utf-8")
    if found.wrong:
        raise UnreadableError(f"{len(found.wrong)} things are wrong. The first: {found.wrong[0]}")
    objects = f"{found.kept} objects kept, {found.left_out.total()} exceptions"
    return f"{mission.campaign} {mission.number}: {found.tiles} tiles, {objects}"


def converted(mission: Mission, folder: Path, comfort: Comfort, texts: dict[int, str]) -> str:
    _ = convert(mission, folder, comfort, texts)
    return compared(mission, folder, comfort, texts)
