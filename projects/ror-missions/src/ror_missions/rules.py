"""Writes the facts of a mission as the first three parts of its rules document."""

import hashlib
from collections import defaultdict
from collections.abc import Iterable, Iterator

from ror_missions import camps, goals, tree
from ror_missions.campaigns import Mission
from ror_missions.goals import label, you
from ror_missions.names import civilization_name, differences, object_name
from ror_missions.originals import AGES, SWITCHED, Original, Player, read

STANCES = {0: "ally", 1: "neutral", 3: "enemy"}
TOWARDS = {"ally": "ally of", "neutral": "neutral towards", "enemy": "enemy of"}
AGE_NAMES = AGES[:4]
TREE = "../README.md#technology"
FOR_ALL = f"See [what goes for all]({TREE})."


def _called(player: Player, original: Original) -> str:
    return f"**You**, {label(player)}" if player is you(original) else label(player)


def _table(original: Original) -> Iterator[str]:
    yield "| Player | Civilization | Starts in | Population limit | Food, wood, gold, stone |"
    yield "|---|---|---|---|---|"
    for player in original.players:
        stock = f"{player.food}, {player.wood}, {player.gold}, {player.stone}"
        civilization = civilization_name(player.civilization)
        yield f"| {_called(player, original)} | {civilization} | {player.age} | {player.population} | {stock} |"


def _stance(one: Player, other: Player) -> str:
    stance = one.stances[other.number - 1]
    return STANCES.get(stance, f"stance {stance}")


def _relations(original: Original) -> Iterator[str]:
    """Name each pair of players once, with the first of the two. When they see each other differently, say both."""
    different: list[str] = []
    for place, one in enumerate(original.players):
        called = "You" if place == 0 else label(one)
        same: defaultdict[str, list[str]] = defaultdict(list)
        for other in original.players[place + 1 :]:
            there, back = _stance(one, other), _stance(other, one)
            if there == back:
                same[there].append(label(other))
            else:
                sees, to = ("see", "you") if place == 0 else ("sees", label(one))
                views = f"{called} {sees} {label(other)} as {there}, and {label(other)} sees {to} as {back}"
                different.append(f"- **Not the same both ways:** {views}")
        if same:
            yield f"- {called}: " + "; ".join(
                f"{TOWARDS.get(stance, stance)} {', '.join(names)}" for stance, names in same.items()
            )
    yield from different
    together = [label(player) for player in original.players if player.wins_with_allies]
    if together:
        yield f"- Win together with their allies: {', '.join(together)}"


def _factions(original: Original) -> Iterator[str]:
    yield f"Map: {original.width} x {original.height} tiles. Places are (x, y)."
    yield ""
    yield from _table(original)
    yield ""
    if len(original.players) > 1:
        yield from _relations(original)
    else:
        yield "Nobody else plays."
    for player in original.players:
        yield ""
        yield f"On the map for {_called(player, original)}:"
        yield ""
        lines = [f"- {line}" for line in camps.described(player.objects)]
        yield from lines or ["- nothing"]
    ownerless = [f"- {line}" for line in camps.described(camps.found_by_you(original.neutral))]
    if ownerless:
        yield from ("", "Belongs to nobody:", "", *ownerless)


def _ages(player: Player) -> str:
    start = AGES.index(player.age)
    if start >= len(AGE_NAMES):
        return "Iron Age, with all its technologies"
    top = start
    while top + 1 < len(AGE_NAMES) and AGE_NAMES[top + 1] not in player.switched_off:
        top += 1
    return player.age if top == start else f"{player.age} to {AGE_NAMES[top]}"


def _listed(kinds: tuple[tuple[str, ...], ...]) -> str:
    parts = (f"{kind}: {', '.join(names)}" for kind, names in zip(tree.KINDS, kinds, strict=True) if names)
    text = "; ".join(parts)
    return text[:1].upper() + text[1:]


def _reach(player: Player, off: Iterable[str], people: str | None = None) -> tree.Reach:
    start = min(AGES.index(player.age), len(AGE_NAMES) - 1)
    standing = {object_name(thing.kind) for thing in player.objects} & set(tree.BUILDINGS)
    return tree.reach(civilization_name(player.civilization) if people is None else people, start, off, standing)


def _limits(player: Player) -> tuple[list[str], dict[str, str]]:
    """Give the switched-off buildings that change something, and why the others change nothing.

    A Town Center always counts, because a player without one can found the first as at a nomad start.
    """
    ages = [name for name in player.switched_off if name in AGES]
    off = [name for name in SWITCHED if name in player.switched_off and name not in AGES]
    by_age = _reach(player, ages, people="").things[0]
    by_people = _reach(player, ages).things[0]
    left, implied = _reach(player, player.switched_off), dict[str, str]()
    for name in reversed(off):
        others = [each for each in off if each != name and each not in implied]
        if name == tree.CENTER or _reach(player, [*ages, *others]) != left:
            continue
        if name not in by_age:
            implied[name] = "already out by the age"
        elif name not in by_people:
            implied[name] = "which this people never has"
        else:
            implied[name] = "already out by what is switched off before it"
    return [name for name in off if name not in implied], implied


def _said_twice(original: Original) -> Iterator[str]:
    """Name what the file switches off although the player could not have it anyway."""
    for player in original.players:
        implied = _limits(player)[1]
        for reason in dict.fromkeys(implied.values()):
            names = ", ".join(name for name in SWITCHED if implied.get(name) == reason)
            yield f"{_called(player, original)}: {names}, {reason}"


def _follows(player: Player) -> str:
    """Say what goes with the switched-off buildings of a player, by the tree of the original."""
    ages_off = [name for name in player.switched_off if name in AGES]
    standing = {object_name(thing.kind) for thing in player.objects}
    left, full = _reach(player, player.switched_off), _reach(player, ages_off)
    said: list[str] = []
    if left.age < full.age:
        said.append(f"The {AGE_NAMES[left.age + 1]} is out of reach, because too few buildings for it are left")
        full = _reach(player, AGE_NAMES[left.age + 1 :])
    lost = full.without(left, player.switched_off)
    if sum(map(len, lost)) > sum(map(len, left.things)):
        said.append(f"Only this is left. {_listed(left.things)}")
    elif any(lost):
        said.append(f"Also gone. {_listed(lost)}")
    works = [name for name in tree.BUILDINGS if name in player.switched_off and name in standing]
    if works:
        said.append(f"Already standing, and counted as working: {', '.join(works)}")
    if not said:
        return ""
    given = "All technologies are given from the start, and whether that opens some of this again is not known. "
    return (given if player.age == AGES[-1] else "") + ". ".join(said)


def _technology(original: Original) -> Iterator[str]:
    yield "| Player | Ages | Switched off |"
    yield "|---|---|---|"
    for player in original.players:
        yield f"| {_called(player, original)} | {_ages(player)} | {', '.join(_limits(player)[0]) or 'nothing'} |"
    yield ""
    twice = "; ".join(_said_twice(original))
    if twice:
        yield f"The file also names, without effect: {twice}."
        yield ""
    follows = [f"- {_called(player, original)}: {text}." for player in original.players if (text := _follows(player))]
    if follows:
        yield f"The limits are these buildings and ages. By [the tree of the original]({TREE}), this goes with them:"
        yield ""
        yield from follows
        yield ""
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    lacking = [text for name, text in differences().items() if any(object_name(thing.kind) == name for thing in things)]
    if lacking:
        yield "No counterpart in Return of Rome:"
        yield ""
        yield from (f"- {text}" for text in lacking)
    else:
        yield f"No counterpart in Return of Rome: nothing in this mission alone. {FOR_ALL}"


def facts_for_rules(mission: Mission) -> list[str]:
    """Read a mission, and give the lines of parts 1 to 3."""
    original = read(mission.content)
    digest = hashlib.sha256(mission.content).hexdigest()
    return [
        *("## 1. Factions", "", *_factions(original), ""),
        *("## 2. Technology limits", "", *_technology(original), ""),
        *("## 3. Victory and defeat", "", *goals.described(original), ""),
        f"Read from the original with the SHA-256 `{digest}`.",
    ]
