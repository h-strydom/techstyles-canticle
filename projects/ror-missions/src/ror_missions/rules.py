"""Writes the facts of a mission as the first three parts of its rules document."""

from collections import defaultdict
from collections.abc import Iterator

from ror_missions import alliances, camps, goals, tree
from ror_missions.allowed import AGE_NAMES, WONDER, limits, reached, wonder_builders
from ror_missions.campaigns import Mission
from ror_missions.goals import label, you
from ror_missions.kept import checksum, load
from ror_missions.names import civilization_name, differences, object_name
from ror_missions.originals import AGES, SWITCHED, Original, Player, colour_in_rome
from ror_missions.start_differences import ours

STANCES = {0: "ally", 1: "neutral", 3: "enemy"}
TOWARDS = {"ally": "ally of", "neutral": "neutral towards", "enemy": "enemy of"}
CAPTURED = "Gaia, and owned by whoever captures it:"
TREE = "../README.md#technology"
FOR_ALL = f"See [what goes for all]({TREE})."


def _called(player: Player, original: Original) -> str:
    return f"**You**, {label(player)}" if player is you(original) else label(player)


def _beside(player: Player, mission: str) -> tuple[str, str]:
    """Give the population limit and the stock of the original, each with ours beside it where it differs."""
    mine = ours(mission, player.number)
    theirs = (player.food, player.wood, player.gold, player.stone)
    stock = tuple(mine.get(name, value) for name, value in zip(("food", "wood", "gold", "stone"), theirs, strict=True))
    population = mine.get("population", player.population)
    shown = [str(player.population), ", ".join(map(str, theirs))]
    if population > player.population:
        shown[0] += f" (ours {population})"
    if stock != theirs:
        shown[1] += f" (ours {', '.join(map(str, stock))})"
    return shown[0], shown[1]


def _table(original: Original, mission: str) -> Iterator[str]:
    yield "| Player | Colour | Civilization | Starts in | Population limit | Food, wood, gold, stone |"
    yield "|---|---|---|---|---|---|"
    for player in original.players:
        population, stock = _beside(player, mission)
        civilization = civilization_name(player.civilization)
        shown = colour_in_rome(player, original.players)
        colour = player.colour if shown == player.colour else f"{player.colour} (here {shown or 'none is free'})"
        first = f"| {_called(player, original)} | {colour} | {civilization}"
        yield f"{first} | {player.age} | {population} | {stock} |"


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


def _ours(original: Original, mission: str) -> Iterator[str]:
    """Name the stances in which we differ from the original, with the reasons of alliances.json."""
    named = alliances.lines(mission)
    if not named:
        return
    yield ""
    yield "Here the stances differ from the original:"
    yield ""
    yield "| Who | Towards | In the original | Here | Why |"
    yield "|---|---|---|---|---|"
    for line, why in named.items():
        who, _, said = line.partition(" ")
        one, other = (original.players[int(number) - 1] for number in who.split(">"))
        before, _, after = said.partition(" ")
        if before == "later":
            before, after = _stance(one, other), f"{after} later"
        yield f"| {_called(one, original)} | {_called(other, original)} | {before} | {after} | {why} |"


def _factions(original: Original, mission: str) -> Iterator[str]:
    yield f"Map: {original.width} x {original.height} tiles. Places are (x, y)."
    yield ""
    yield from _table(original, mission)
    yield ""
    if len(original.players) > 1:
        yield from _relations(original)
    else:
        yield "Nobody else plays."
    yield from _ours(original, mission)
    for player in original.players:
        yield ""
        yield f"On the map for {_called(player, original)}:"
        yield ""
        lines = [f"- {line}" for line in camps.described(player.objects)]
        yield from lines or ["- nothing"]
    waiting, taken = camps.gaia(original.neutral)
    for title, things in (("Gaia, meant for you and for no computer player:", waiting), (CAPTURED, taken)):
        if things:
            yield from ("", title, "", *(f"- {line}" for line in camps.described(things)))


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


def _said_twice(original: Original) -> Iterator[str]:
    """Name what the file switches off although the player could not have it anyway."""
    for player in original.players:
        implied = limits(player)[1]
        for reason in dict.fromkeys(implied.values()):
            names = ", ".join(name for name in SWITCHED if implied.get(name) == reason)
            yield f"{_called(player, original)}: {names}, {reason}"


def _follows(player: Player) -> str:
    """Say what goes with the switched-off buildings of a player, by the tree of the original."""
    ages_off = [name for name in player.switched_off if name in AGES]
    standing = {object_name(thing.kind) for thing in player.objects}
    off = [*player.switched_off, WONDER]  # The Wonder has a line of its own.
    left, full = reached(player, off), reached(player, [*ages_off, WONDER])
    said: list[str] = []
    if left.age < full.age:
        said.append(f"The {AGE_NAMES[left.age + 1]} is out of reach, because too few buildings for it are left")
        full = reached(player, [*AGE_NAMES[left.age + 1 :], WONDER])
    lost = full.without(left, off)
    if sum(map(len, lost)) > sum(map(len, left.things)):
        said.append(f"Only this is left. {_listed(left.things)}")
    elif any(lost):
        said.append(f"Also gone. {_listed(lost)}")
    works = [name for name in tree.BUILDINGS if name in off and name in standing and name != WONDER]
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
        yield f"| {_called(player, original)} | {_ages(player)} | {', '.join(limits(player)[0]) or 'nothing'} |"
    yield ""
    twice = "; ".join(_said_twice(original))
    if twice:
        yield f"The file also names, without effect: {twice}."
        yield ""
    builders = [_called(player, original) for player in wonder_builders(original)]
    if builders:
        yield f"[A Wonder](../README.md#wonders) may be built by: {', '.join(builders)}."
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


def facts_for_rules(mission: Mission, name: str) -> list[str]:
    """Read a mission, and give the lines of parts 1 to 3. `name` is that of our lists."""
    original = load(mission)
    digest = checksum(mission)
    return [
        *("## 1. Factions", "", *_factions(original, name), ""),
        *("## 2. Technology limits", "", *_technology(original), ""),
        *("## 3. Victory and defeat", "", *goals.described(original), ""),
        f"Read from the original with the SHA-256 `{digest}`.",
    ]
