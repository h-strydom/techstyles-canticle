"""The civilizations that a new game can be started with, and what each of them has, in our own words."""

from functools import cache

from crucible.civs.load import load
from crucible.civs.model import AGES, Piece
from crucible.civs.origins import origins
from crucible.civs.words import Words
from crucible.mixing.model import FIRST
from crucible.screen.board import art
from crucible.screen.values import Choice, CivCard, Topic

_TRAINS = "You can train: "
_FOR_ALL = ("You and your allies: ", "For your whole team: ")  # the heading of a team bonus says this


def _unit(words: Words, piece: Piece) -> str:
    effects = piece.versions["normal"]
    if len(effects) == 1 and effects[0].do == "train":
        return effects[0].on[0]  # the elite form comes with it, as with every unit
    return words.text(piece, "normal").removeprefix(_TRAINS)


def _team(words: Words, piece: Piece) -> str:
    said = words.text(piece, "normal")
    for start in _FOR_ALL:
        said = said.removeprefix(start)
    return said


def _topics(words: Words, pieces: list[Piece]) -> tuple[Topic, ...]:
    slots = {slot: [each for each in pieces if each.slot == slot] for slot in ("bonus", "unit", "technology", "team")}
    techs = sorted(slots["technology"], key=lambda piece: AGES.index(piece.age))
    found = (
        ("Bonuses", tuple(words.text(each, "normal") for each in slots["bonus"])),
        ("Unique units" if len(slots["unit"]) > 1 else "Unique unit", tuple(_unit(words, e) for e in slots["unit"])),
        ("Unique techs", tuple(words.text(each, "normal") for each in techs)),
        ("Team bonus", tuple(_team(words, each) for each in slots["team"])),
    )
    return tuple(Topic(title, lines) for title, lines in found if lines)


@cache
def choice() -> Choice:
    """Give every civilization of the data, by its name. Each shows its own pieces as they are."""
    catalogue = load()
    words = Words(catalogue)
    civs: dict[str, list[Piece]] = {}
    for piece in catalogue.pieces.values():
        civs.setdefault(piece.civ, []).append(piece)
    cards = tuple(CivCard(civ, art(civ), origins()[civ].line, _topics(words, civs[civ])) for civ in sorted(civs))
    return Choice(cards, FIRST)


def civs() -> frozenset[str]:
    """Name every civilization."""
    return frozenset(each.name for each in choice().civs)
