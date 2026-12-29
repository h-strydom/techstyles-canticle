"""Says in our own words how an original mission is won and lost."""

from collections import Counter
from collections.abc import Iterator

from ror_missions.allowed import wonder_builders
from ror_missions.camps import BUILDINGS, place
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
YEARS = "for 2000 years"  # As the texts of the game count time.
ENEMY, ALLY = 3, 0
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
    several = f"{condition.number} {thing} of {owner} destroyed"
    nothing = f"the file asks for the destruction of 0 things of {owner}, which may mean that nothing is left"
    return {
        "capture": f"hold {things.named(condition.target)}",
        "create": f"own {condition.number} {thing}",
        "destroy": f"{things.named(condition.target)} is destroyed",
        "destroy several": several if condition.number else nothing,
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


def asks_for_conquest(original: Original) -> bool:
    if len(original.players) == 1:
        return False
    mode = original.victory["mode"]
    return mode in (MODES.index("standard"), MODES.index("conquest")) or original.victory["conquest"] > 0


def must_build(original: Original) -> bool:
    """Tell whether a goal of the person is a building of their own. Then the defeat of all others does not win."""
    return any(
        condition.kind.startswith("create") and object_name(condition.object_kind) in BUILDINGS
        for condition in you(original).conditions
    )


def can_build(original: Original) -> bool:
    """Tell whether the person has a villager or a Town Center, or finds one that belongs to nobody.

    Without one he never builds or trains, and then only the goals win (the owner, 2026-12-29). A Priest who converts a
    villager of an enemy does not count.
    """
    return any(
        object_name(each.kind) in ("Villager", "Town Center") for each in (*you(original).objects, *original.neutral)
    )


def _held_long(original: Original) -> str:
    """Say what the standard rules count, as far as this mission has it."""
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    here = {object_name(thing.kind) for thing in things}
    found = ["a Wonder stands"] if wonder_builders(original) else []
    found += [f"all {what} are held" for name, what in (("Ruins", "Ruins"), ("Artifact", "Artifacts")) if name in here]
    return " or ".join(found) + f" {YEARS}" if found else ""


def _whole_map(original: Original) -> list[str]:
    """Give the goals that the file sets for every player, except the defeat of the others."""
    victory = original.victory
    if victory["mode"] == MODES.index("standard"):
        return [held] if (held := _held_long(original)) else []
    if victory["mode"] != MODES.index("custom"):
        return []
    found = [f"hold {victory[name]} {thing}" for name, thing in OF_THE_MAP.items() if victory[name] > 0]
    return found + [f"{victory[name]} {name}" for name in ("exploration", "gold") if victory[name] > 0]


def _conquest(original: Original) -> tuple[str, str]:
    """Say who must fall, and what the file leaves open. Only somebody whom you see as an enemy surely counts."""
    person = you(original)
    stances = {player: person.stances[player.number - 1] for player in original.players[1:]}
    against = [label(player) for player in enemies(original)]
    others = [label(player) for player, stance in stances.items() if stance not in (ENEMY, ALLY)]
    if not against:
        return "", (
            "The file also counts conquest, but it gives you no enemy, so it does not say who would have to fall. "
            + "Whether it wins with us is in [the rules](../README.md#comfort)."
        )
    unclear = (
        f"Whether {' and '.join(others)}, who are neutral to you, must fall as well is not known." if others else ""
    )
    return f"all enemies are defeated: {', '.join(against)}", unclear


def _defeats_wanted(original: Original) -> set[int] | None:
    """Give the players whom you must defeat, if your goals ask for nothing else."""
    conditions = you(original).conditions
    if not conditions or any(condition.kind != "defeat a player" for condition in conditions):
        return None
    return {condition.player for condition in conditions}


def enemies(original: Original) -> list[Player]:
    """Give the opponents whom the person sees as an enemy at the start."""
    person = you(original)
    return [player for player in original.players[1:] if person.stances[player.number - 1] == ENEMY]


def asks_for_everything(original: Original) -> bool:
    """Tell whether a player must meet all goals of the file together, and not any one of them."""
    return original.victory["mode"] == MODES.index("custom") and original.victory["all conditions"] > 0


def goal_text(original: Original, condition: Condition) -> str:
    return _sentence(condition, _Things(original))


def says_the_same(original: Original) -> bool:
    """Tell whether your goals and conquest come to the same, however the neutral players count."""
    wanted = _defeats_wanted(original)
    stances = you(original).stances
    against = {player.number for player in original.players[1:] if stances[player.number - 1] != ALLY}
    return wanted is not None and wanted == against


def _unused(original: Original) -> Iterator[str]:
    """Settings that the file holds, and that its way to win does not ask for."""
    if original.victory["mode"] == MODES.index("custom"):
        return
    for name in SETTINGS[1:-1]:
        if value := max(original.victory[name], 0):
            yield f"The file also holds the setting `{name} {value}`, which this mode does not use."


def _winning(original: Original, things: _Things) -> Iterator[str]:
    own, ways = _goals(you(original), things), _whole_map(original)
    together = asks_for_everything(original)
    if together:
        own += [each for each in ways if each not in own]
        ways = []
    counts = asks_for_conquest(original) and not says_the_same(original)
    fall, unclear = _conquest(original) if counts else ("", "")
    if own:
        yield "**You win** when " + ("all of this is true:" if len(own) > 1 else "this is true:")
        yield "\n".join(f"- {each}" for each in own)
    if fall and not (together and own):
        ways.insert(0, fall)
    yield from (f"**{'You also win' if own else 'You win'}** when this is true: {each}." for each in ways)
    if fall and together and own:
        yield f"The file also sets `conquest`, and asks for all goals. Read strictly, this must be true too: {fall}."
    if unclear:
        yield unclear
    if len(original.players) > 1 and not asks_for_conquest(original):
        yield "To defeat every enemy does not win by itself."


def _losing(original: Original, things: _Things) -> Iterator[str]:
    rivals = _rivals(original)
    yield "**You lose** when you are defeated" + (", or when one of these reaches its goal:" if rivals else ".")
    if rivals:
        yield "\n".join(f"- {label(rival)}: {'; and '.join(_goals(rival, things))}" for rival in rivals)
    held = _held_long(original) if original.victory["mode"] == MODES.index("standard") else ""
    if held and len(original.players) > 1:
        yield f"The standard rules count for the others as well: an opponent wins when {held}."


def described(original: Original) -> Iterator[str]:
    """Give the lines about winning and losing."""
    things = _Things(original)
    for paragraph in (*_winning(original, things), *_losing(original, things), *_unused(original)):
        yield from paragraph.split("\n")
        yield ""


def _rivals(original: Original) -> list[Player]:
    return [player for player in original.players[1:] if player.conditions]
