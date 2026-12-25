"""Prints the facts of an original mission in full. The rules documents hold them in short.

No text of the game is in them except the players' names.
"""

import hashlib
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator

from ror_missions.campaigns import Mission
from ror_missions.names import civilization_name, has_name, object_name, terrain_name
from ror_missions.originals import MODES, Condition, Object, Original, Player, read

SHOWN_PLACES = 8
STANCES = {0: "ally", 1: "neutral", 3: "enemy"}


def _place(thing: Object) -> str:
    return f"({int(thing.x)}, {int(thing.y)})"


def _places(things: list[Object]) -> str:
    if len(things) <= SHOWN_PLACES:
        return " ".join(map(_place, things))
    across, down = [int(thing.x) for thing in things], [int(thing.y) for thing in things]
    return f"from ({min(across)}, {min(down)}) to ({max(across)}, {max(down)})"


def _objects(things: Iterable[Object]) -> Iterator[str]:
    """Group the objects by name, the most frequent first."""
    groups: defaultdict[str, list[Object]] = defaultdict(list)
    for thing in things:
        groups[object_name(thing.kind)].append(thing)
    for name, group in sorted(groups.items(), key=lambda each: (-len(each[1]), each[0])):
        yield f"  {len(group)} {name}: {_places(group)}"


def _condition(condition: Condition, owners: dict[int, tuple[Object, str]]) -> str:
    parts = [condition.kind]
    if condition.object_kind > 0:
        parts.append(object_name(condition.object_kind))
    for word, number in (("move", condition.moved), ("target", condition.target)):
        if number in owners:
            thing, owner = owners[number]
            parts.append(f"{word} the {object_name(thing.kind)} of {owner} at {_place(thing)}")
    if condition.player > 0:
        parts.append(f"player {condition.player}")
    if any(condition.area):
        x1, y1, x2, y2 = condition.area
        parts.append(f"area ({x1}, {y1}) to ({x2}, {y2})")
    if condition.number:
        parts.append(f"number {condition.number}")
    if condition.amount:
        parts.append(f"amount {condition.amount}")
    return "  To win: " + ", ".join(parts)


def _player(player: Player, others: Iterable[Player], owners: dict[int, tuple[Object, str]]) -> Iterator[str]:
    kind = "human" if player.human else "computer"
    yield f"\nPlayer {player.number}, {player.name}: {kind}, {civilization_name(player.civilization)}, {player.age}"
    stock = f"{player.food} food, {player.wood} wood, {player.gold} gold, {player.stone} stone"
    yield f"  {stock}, population limit {player.population}"
    if player.switched_off:
        yield f"  Switched off: {', '.join(player.switched_off)}"
    seen = [
        f"player {other.number} {STANCES.get(stance, f'stance {stance}')}"
        for other in others
        if other is not player
        for stance in (player.stances[other.number - 1],)
    ]
    if seen:
        yield f"  Sees: {', '.join(seen)}"
    yield from (_condition(condition, owners) for condition in player.conditions)
    yield from _objects(player.objects)


def _owners(original: Original) -> dict[int, tuple[Object, str]]:
    found = {thing.id: (thing, "nobody") for thing in original.neutral}
    for player in original.players:
        found |= {thing.id: (thing, f"player {player.number}") for thing in player.objects}
    return found


def _terrain(original: Original) -> str:
    shares: Counter[str] = Counter()
    for kind, tiles in Counter(original.terrain).items():
        shares[terrain_name(kind)] += tiles
    whole = len(original.terrain)
    return ", ".join(f"{name} {round(100 * tiles / whole)}%" for name, tiles in shares.most_common())


def _victory(original: Original) -> str:
    mode = original.victory["mode"]
    extra = [
        f"{name} {value}" if value > 1 else name
        for name, value in original.victory.items()
        if value > 0 and name != "mode"
    ]
    return ", ".join([f"mode {MODES[mode] if 0 <= mode < len(MODES) else mode}", *extra])


def summary(mission: Mission) -> str:
    """Read a mission, and describe it in one line."""
    original = read(mission.content)
    computers = sum(not player.human for player in original.players)
    size = f"{original.width} x {original.height}"
    digest = hashlib.sha256(mission.content).hexdigest()
    return f"{mission.campaign} {mission.number}: {size}, {computers} computer players, {digest}"


def facts(mission: Mission) -> Iterator[str]:
    """Read a mission, and give the lines that describe it."""
    original = read(mission.content)
    owners = _owners(original)
    yield f"{mission.campaign}, mission {mission.number}"
    yield f"SHA-256: {hashlib.sha256(mission.content).hexdigest()}"
    yield f"Map: {original.width} x {original.height}. {_terrain(original)}"
    yield f"Victory: {_victory(original)}"
    for player in original.players:
        yield from _player(player, original.players, owners)
    yield "\nNobody's"
    yield from _objects(thing for thing in original.neutral if has_name(thing.kind))
    unnamed = [thing.kind for thing in original.neutral if not has_name(thing.kind)]
    if unnamed:
        yield f"  {len(unnamed)} objects of {len(set(unnamed))} kinds without a name here, such as trees"
