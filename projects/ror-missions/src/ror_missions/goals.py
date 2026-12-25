"""Says in our own words how an original mission is won and lost."""

from collections import Counter
from collections.abc import Iterator

from ror_missions.camps import place
from ror_missions.names import object_name
from ror_missions.originals import AGES, MODES, SETTINGS, Condition, Object, Original, Player

# What the game counts for each player, by its number in the file.
STOCKS = {0: "food", 1: "wood", 2: "stone", 3: "gold", 11: "villagers and soldiers"}
HELD = {13: "Discoveries", 14: "Ruins", 7: "Artifacts"}
AGE = 6  # Counted from 1, while the starting age of a player counts from 0.
PERSONS = frozenset(
    {
        *("Achilles", "Ajax", "Alexander", "Archimedes", "Caesar", "Cleopatra's Barge", "Hannibal", "Hector"),
        *("Muwatalli", "Odysseus", "Paris", "Prince Shotoku", "Ramesses", "Scipio", "Vercingetorix", "Xerxes", "Xu Fu"),
    }
)
ALL_DEFEATED = "all enemies are defeated"
OF_THE_MAP = {"ruins": "Ruins", "artifacts": "Artifacts", "discoveries": "Discoveries"}


def label(player: Player) -> str:
    """Name a player with the number, because some missions have three players of one name.

    Some names in the files have a space that looks like any other and is not.
    """
    return f"{player.name.replace('\u00a0', ' ') or 'no name'} ({player.number})"


class _Things:
    """Every object of a mission, with the name of its owner."""

    def __init__(self, original: Original) -> None:
        self._found: dict[int, tuple[Object, str]] = {thing.id: (thing, "") for thing in original.neutral}
        self._names: dict[int, str] = {player.number: label(player) for player in original.players}
        for player in original.players:
            owner = "" if player is you(original) else f" of {label(player)}"
            self._found |= {thing.id: (thing, owner) for thing in player.objects}

    def named(self, number: int) -> str:
        if number not in self._found:
            return f"object {number}, which is not on the map"
        thing, owner = self._found[number]
        name = object_name(thing.kind)
        return f"{name if name in PERSONS else f'the {name}'}{owner} at {place(thing)}"

    def player(self, number: int) -> str:
        return self._names.get(number, f"player {number}")


def you(original: Original) -> Player:
    """The person at the computer is the first player. A few files also call some computer players human."""
    return original.players[0]


def _have(condition: Condition) -> str:
    if condition.number == AGE:
        return f"the {AGES[condition.amount - 1]} is reached"
    if condition.number in HELD:
        return f"hold {condition.amount} {HELD[condition.number]}"
    return f"{condition.amount} {STOCKS.get(condition.number, f'of stock {condition.number}')} at one moment"


def _sentence(condition: Condition, things: _Things) -> str:
    thing = object_name(condition.object_kind)
    owner = things.player(condition.player)
    area = "({}, {}) to ({}, {})".format(*condition.area)
    lost = f"{condition.number} {thing} of {owner} destroyed" if condition.number else f"{owner} has nothing left"
    return {
        "capture": f"hold {things.named(condition.target)}",
        "create": f"own {condition.number} {thing}",
        "destroy": f"{things.named(condition.target)} is destroyed",
        "destroy several": lost,
        "bring to an area": f"{things.named(condition.moved)} is brought into {area}",
        "bring to an object": f"{things.named(condition.moved)} is brought to {things.named(condition.target)}",
        "have": _have(condition),
        "create in an area": f"own {condition.number} {thing} inside {area}",
        "destroy all": f"{owner} has no {thing} left",
        "defeat a player": f"{owner} is defeated",
    }.get(condition.kind, condition.kind)


def _goals(player: Player, things: _Things) -> list[str]:
    counted = Counter(_sentence(condition, things) for condition in player.conditions)
    return [text if number == 1 else f"{text} (the file says it {number} times)" for text, number in counted.items()]


def _for_all(original: Original) -> tuple[list[str], bool]:
    """Give the goals that the file sets for every player, and whether they must all be reached together."""
    victory = original.victory
    mode = victory["mode"]
    if mode == MODES.index("standard"):
        return [f"{ALL_DEFEATED}, or a Wonder, all Ruins or all Artifacts are held long enough"], False
    found = [ALL_DEFEATED] if victory["conquest"] or mode == MODES.index("conquest") else []
    if mode == MODES.index("custom"):
        found += [f"hold {victory[name]} {thing}" for name, thing in OF_THE_MAP.items() if victory[name] > 0]
        found += [f"{victory[name]} {name}" for name in ("exploration", "gold") if victory[name] > 0]
        return found, bool(victory["all conditions"])
    return found, False


def _unused(original: Original) -> Iterator[str]:
    """Settings that the file holds, and that its way to win does not ask for."""
    if original.victory["mode"] == MODES.index("custom"):
        return
    for name in SETTINGS[1:-1]:
        if value := max(original.victory[name], 0):
            yield f"The file also holds the setting `{name} {value}`, which this mode does not use."


def described(original: Original) -> Iterator[str]:
    """Give the lines about winning and losing."""
    things = _Things(original)
    own = _goals(you(original), things)
    for_all, together = _for_all(original)
    unclear = together and ALL_DEFEATED in for_all and len(own) + len(for_all) > 1
    if together:
        own += [each for each in for_all if each not in own and not (unclear and each == ALL_DEFEATED)]
        for_all = []
    if own:
        yield "**You win** when " + ("all of this is true:" if len(own) > 1 else "this is true:")
        yield ""
        yield from (f"- {each}" for each in own)
        yield ""
    for each in for_all:
        yield f"**{'You also win' if own else 'You win'}** when this is true: {each}."
        yield ""
    if not any(ALL_DEFEATED in each for each in (*own, *for_all)):
        yield "To defeat every enemy does not win by itself."
        yield ""
    if unclear:
        yield "The file also sets `conquest`, and asks for all goals. Read strictly, all enemies must fall too."
        yield ""
    yield "**You lose** when you are defeated" + (
        ", or when one of these reaches its goal:" if _rivals(original) else "."
    )
    if _rivals(original):
        yield ""
        for rival in _rivals(original):
            yield f"- {label(rival)}: {'; and '.join(_goals(rival, things))}"
    for each in _unused(original):
        yield ""
        yield each


def _rivals(original: Original) -> list[Player]:
    return [player for player in original.players[1:] if player.conditions]
