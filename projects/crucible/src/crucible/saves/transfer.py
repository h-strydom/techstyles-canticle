"""A save as one text, to keep it or to take it to another computer.

The text is a tag with the number of its form, and behind it the save as compressed base64. It comes from anywhere,
so all of it is checked, and its size also once it is unpacked.
"""

import base64
import binascii
import json
import zlib
from dataclasses import replace
from typing import cast

from crucible.melee import save_file
from crucible.melee.fought import Fought
from crucible.melee.model import Chosen, Rolled
from crucible.melee.save import Save
from crucible.report_numbers import MINUTES

FORM = 2  # the old Crucible had the first one, with the data of another game
TAG = f"CRUCIBLE{FORM}:"
ENDING = ".crucible"
# A save keeps every battle with its numbers, about 10,000 bytes each, so these hold some thousand battles.
MAX_TEXT = 16_000_000  # characters
MAX_UNPACKED = 64_000_000  # bytes
# No save of a game comes near these. They keep a made-up one from filling the memory or running for ever.
MAX_NUMBER = 10**12
MAX_WORD = 200
MAX_ENEMIES = 7
MAX_POTENTIAL = 1000
# These are counted out one by one when a battle is paid and written, so they stay small.
MAX_LEVEL = 10  # of a modifier
MAX_POINTS = 1000  # of a modifier
MAX_MODIFIERS = 30  # of one kind in a battle, or for one enemy
MAX_UPGRADE_LEVEL = 1000  # of the Glory Store
MAX_PLAYERS = MAX_ENEMIES + 1

DAMAGED = "That save is damaged. Copy the whole text again, or choose its file."
CUT = "That save is cut short. Copy the whole text again, or choose its file."
NEWER = "That save is from a newer version of Crucible. Update the program, then import it."
NOT_A_SAVE = "That is not a save of Crucible."
TOO_LARGE = "That is too large to be a save."
TOO_LARGE_TO_EXPORT = "This save is too large to be imported again, so it was not exported."


class RefusedError(ValueError):
    """The text cannot be taken. The message says why."""


LAPSED = "Its Crucible run was of a theme that is gone, so it is left out and a new one is due."


def _written(save: Save) -> str:
    return json.dumps(save_file.stored(save), separators=(",", ":"))


def export(save: Save) -> str:
    """Give the save as a text.

    Raises:
        RefusedError: no import would take it, so it is not given.
    """
    content = _written(save).encode()
    text = TAG + base64.urlsafe_b64encode(zlib.compress(content, 9)).decode("ascii")
    if len(text) > MAX_TEXT or len(content) > MAX_UNPACKED:
        raise RefusedError(TOO_LARGE_TO_EXPORT)
    return text


def _body(text: str) -> str:
    if len(text) > MAX_TEXT:
        raise RefusedError(TOO_LARGE)
    text = "".join(text.split())  # a text that was broken into lines still reads
    if not text:
        raise RefusedError("There is nothing to import.")
    if text.startswith("CRUCIBLE1."):
        raise RefusedError(
            "That is an export of the old Crucible. Its saves are of another game and do not fit this one."
        )
    if text.startswith(TAG):
        return text.removeprefix(TAG)
    number = text.removeprefix("CRUCIBLE").partition(":")[0]
    if text.startswith("CRUCIBLE") and number.isdecimal() and int(number[:6]) > FORM:
        raise RefusedError(NEWER)
    raise RefusedError(f"{NOT_A_SAVE} An exported save starts with {TAG}")


def _unpacked(body: str) -> bytes:
    try:
        packed = base64.b64decode(body + "=" * (-len(body) % 4), altchars=b"-_", validate=True)
        unpack = zlib.decompressobj()
        found = unpack.decompress(packed, MAX_UNPACKED + 1)
    except (binascii.Error, ValueError, zlib.error) as error:
        raise RefusedError(DAMAGED) from error
    if len(found) > MAX_UNPACKED:
        raise RefusedError(TOO_LARGE)
    if not unpack.eof:
        raise RefusedError(CUT)
    if unpack.unused_data:
        raise RefusedError(DAMAGED)
    return found


def _sane(value: object) -> bool:
    if isinstance(value, dict):
        found = cast("dict[str, object]", value)
        return all(map(_sane, (*found.keys(), *found.values())))
    if isinstance(value, list):
        return all(map(_sane, cast("list[object]", value)))
    if isinstance(value, str):
        return len(value) <= MAX_WORD
    if isinstance(value, float):
        return False  # a save holds whole numbers only
    return not isinstance(value, int) or abs(value) <= MAX_NUMBER


def _same(given: object, made: object) -> bool:
    """Say whether the save holds all that was given: nothing was left out, and nothing turned into another kind."""
    if isinstance(given, dict):
        theirs = cast("dict[str, object]", given)
        ours = cast("dict[str, object]", made) if isinstance(made, dict) else {}
        return isinstance(made, dict) and all(key in ours and _same(value, ours[key]) for key, value in theirs.items())
    if isinstance(given, list):
        first = cast("list[object]", given)
        second = cast("list[object]", made) if isinstance(made, list) else []
        return isinstance(made, list) and len(first) == len(second) and all(map(_same, first, second))
    return type(given) is type(made) and given == made


def _refusal(raw: object) -> str:
    """Say why what was unpacked is not to be read, or nothing."""
    if not isinstance(raw, dict):
        return NOT_A_SAVE
    version = cast("dict[str, object]", raw).get("version")
    if type(version) is not int:
        return NOT_A_SAVE
    if version > save_file.VERSION:
        return NEWER
    if version not in save_file.READABLE:
        return NOT_A_SAVE
    return ""


def _modifiers(found: tuple[Chosen, ...], lowest: int) -> bool:
    return len(found) <= MAX_MODIFIERS and all(
        1 <= each.level <= MAX_LEVEL and lowest <= each.points <= MAX_POINTS for each in found
    )


def _battle(rolled: Rolled) -> bool:
    """Say whether a roll could have made this. Only a Global may have points below 0: it helps the player."""
    return (
        0 <= rolled.potential <= MAX_POTENTIAL
        and 0 <= rolled.chaos <= MAX_POTENTIAL
        and len(rolled.enemies) <= MAX_ENEMIES
        and all(_modifiers(each.curses, 0) for each in rolled.enemies)
        and _modifiers(rolled.boons, 0)
        and _modifiers(rolled.ally_gifts, 0)
        and _modifiers(rolled.globals, -MAX_POINTS)
    )


def _possible(save: Save) -> bool:
    """Say whether the numbers that the program counts with are those of a game."""
    run = save.run
    past = (each.rolled for each in (*save.battles, *save.run_battles))
    battles = [
        each for each in (save.current, save.previous, save.playing, *(run.battles if run else ()), *past) if each
    ]
    cards = (*run.cards, *run.picks) if run else ()
    return (
        0 <= save.potential_max <= MAX_POTENTIAL
        and 0 <= (save.potential or 0) <= MAX_POTENTIAL
        and 0 <= save.chaos <= MAX_POTENTIAL
        and all(map(_battle, battles))
        and _modifiers(cards, 0)
        and (run is None or 0 <= run.extra_boons <= MAX_UPGRADE_LEVEL)
        and all(
            0 <= level <= MAX_UPGRADE_LEVEL
            for level in (*save.upgrades.values(), *(run.upgrades.values() if run else ()))
        )
    )


def _bounded(battle: Fought) -> bool:
    """Say whether a battle of the past holds no more than a battle can."""
    courses = (values for each in battle.players for values in each.course.values())
    return len(battle.players) <= MAX_PLAYERS and all(len(values) <= MINUTES for values in courses)


def _lapsed(raw: object, save: Save) -> bool:
    """Say whether the run of the text was left out, as one of a theme that is gone is when a file is read."""
    return save.run is None and isinstance(cast("dict[str, object]", raw).get("run"), dict)


def _checked(content: bytes) -> tuple[Save, bool]:
    try:
        raw = cast("object", json.loads(content))
        refused = _refusal(raw)
        save = None if refused else save_file.parse(content)
        given = save_file.in_todays_form(cast("dict[str, object]", raw)) if save else {}
        lapsed = save is not None and _lapsed(given, save)
        if lapsed:
            given |= {"run": None}
        # A later build may hold anything where this one knows nothing, so only what is known is held to its form.
        if save and not (
            _sane(save_file.stored(save, later=False)) and _same(given, cast("object", json.loads(_written(save))))
        ):
            refused = DAMAGED
    except save_file.DAMAGE as error:
        raise RefusedError(DAMAGED) from error
    if save is None or refused:
        raise RefusedError(refused)
    if not _possible(save) or not all(map(_bounded, (*save.battles, *save.run_battles))):
        raise RefusedError(DAMAGED)
    return save, lapsed


def read(text: str) -> Save:
    """Give the save of a text. A battle that was out is not taken along: it belongs to the game that it was put into.

    Raises:
        RefusedError: the text is no save that can be taken.
    """
    return taken(text)[0]


def taken(text: str) -> tuple[Save, str]:
    """Give the save of a text as `read` does, and what of it was left out, if anything.

    Raises:
        RefusedError: the text is no save that can be taken.
    """
    save, lapsed = _checked(_unpacked(_body(text)))
    run = replace(save.run, mark=0) if save.run else None
    return replace(save, playing=None, playing_as=None, mark=0, run=run), LAPSED if lapsed else ""
