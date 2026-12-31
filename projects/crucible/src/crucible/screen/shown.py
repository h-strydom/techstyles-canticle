"""The words of a row of the home page."""

import re
from datetime import UTC, datetime
from typing import final

from crucible.melee.save import Save
from crucible.melee.yours import yours
from crucible.mixing.have import main_civ
from crucible.mixing.stock import Stock
from crucible.saves.shelf import KEPT_DAYS
from crucible.screen import choose
from crucible.screen.board import Cards, art
from crucible.screen.values import SaveLine

NAME_LENGTH = 32  # as the field of a name takes
_REFUSED_IN_FILES = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
# Names that Windows keeps for itself, whatever stands behind a dot.
_DEVICES = re.compile(r"(con|prn|aux|nul|com\d|lpt\d)(\..*)?", re.IGNORECASE)


def clean_name(wanted: str) -> str:
    """Give a name of one line, short enough, or nothing."""
    return " ".join("".join(each for each in wanted if each.isprintable()).split())[:NAME_LENGTH].strip()


def free_name(wanted: str, taken: set[str]) -> str:
    """Give the name, with a number when another save has it."""
    found, number = wanted, 1
    while found in taken:
        number += 1
        found = f"{wanted[: NAME_LENGTH - len(str(number)) - 1].rstrip()} {number}"
    return found


def file_stem(name: str) -> str:
    """Give what a file of this save can be called."""
    stem = _REFUSED_IN_FILES.sub("", name).strip(". ")
    return "save" if not stem or _DEVICES.fullmatch(stem) else stem


def _moment(played: str) -> datetime | None:
    try:
        found = datetime.fromisoformat(played)
    except ValueError:
        return None
    return found if found.tzinfo else None


def past(played: str) -> str:
    """Keep a time that has been, in the form that orders the rows."""
    found = _moment(played)
    return found.astimezone(UTC).isoformat() if found and found <= datetime.now(UTC) else ""


def _when(played: str, now: datetime) -> str:
    found = _moment(played)
    if not found:
        return "not played yet"
    day = found.astimezone(now.tzinfo).date()
    if day == now.date():
        return "played today"
    year = "" if day.year == now.year else f" {day.year}"
    return f"played {day.day} {day:%B}{year}"


def _wins(count: int) -> str:
    return "1 win" if count == 1 else f"{count} wins"


def broken(name: str, problem: str) -> SaveLine:
    """Give the row of a file that cannot be read."""
    parting = f"{problem} It stays in the recycle folder for {KEPT_DAYS} days."
    return SaveLine(name, "Unreadable save", "", "", problem, 0, 0, 0, problem, parting)


@final
class Rows:
    """Says what a save holds."""

    def __init__(self, cards: Cards, stock: Stock | None) -> None:
        """Take what the table is made of."""
        self._cards, self._stock = cards, stock

    def civ(self, save: Save) -> str:
        """Give the civilization that a save plays."""
        return yours(save.mixing, self._stock).civ

    def name(self, save: Save) -> str:
        """Give the name of a save."""
        return save.name or self.civ(save)

    def check(self, save: Save) -> None:
        """Make all that the screens make of a save, so that one that they cannot show or play is found now.

        Raises:
            ValueError: it names a civilization that there is none of. Also the others of `save_file.DAMAGE`.
        """
        battles = [each for each in (save.current, save.previous) if each]
        named = {
            self.civ(save),
            save.mixing.civ,
            main_civ(save.mixing),
            *save.mixing.unlocked,
            *(mix.civ for mix in save.mixing.mixes),
        }
        for found in battles:
            _ = self._cards.board(found)
            named |= {enemy.civ for enemy in found.enemies} | ({found.ally} if found.ally else set())
        if unknown := named - choose.civs():
            raise ValueError(f"No civilization of the name {min(unknown)}.")

    def line(self, name: str, save: Save) -> SaveLine:
        """Give the row of a save."""
        civ, won = self.civ(save), _wins(save.won)
        shards = sum(amount for key, amount in save.purse.items() if key.partition(":")[0] in {"shards", "region"})
        return SaveLine(
            id=name,
            name=self.name(save),
            civ=civ,
            art=art(civ),
            about=f"{civ} · {won} · {_when(save.played, datetime.now().astimezone())}",
            glory=save.purse.get("glory", 0),
            shards=shards,
            crowns=save.purse.get("crowns", 0),
            problem="",
            parting=f"{civ}, {won}. It stays in the recycle folder for {KEPT_DAYS} days.",
        )
