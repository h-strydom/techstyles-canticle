"""Writes the triggers that make those who waited under a flag (held.py), also where a computer player has built.

Flags block no building (F-0006). That nobody is created on a tile with a building is assumed: so whoever is not on his
tile after a few seconds is tried on a spare tile near it, one after the other.
"""

from ror_missions.camps import BUILDINGS, WALLS
from ror_missions.conversion import left_out, new_object
from ror_missions.grid import on_grid
from ror_missions.names import object_name
from ror_missions.originals import Object, Original
from ror_missions.reach import CLOSED, Ground, pieces
from scenarios.library import Scenario, Trigger, new_trigger

type Tile = tuple[int, int]

LATE, NEXT = 5, 2  # Seconds that the own tile, and then a spare one, has to show somebody.
SPARES = 3  # At most. Where many wait side by side, there is not room for so many.
NEAR = 3  # Tiles from the own one.
CLEAR = 2  # Tiles that a spare one keeps from the others where it can: a House on one leaves the other free.
ROCK = 396  # It blocks no way, but whether the game makes somebody on it is not known.


def _home(thing: Object) -> Tile:
    x, y = on_grid(new_object(thing.kind), thing.x, thing.y)
    return int(x), int(y)


def _apart(one: Tile, other: Tile) -> int:
    return max(abs(one[0] - other[0]), abs(one[1] - other[1]))


def tiles(original: Original, waiting: list[Object]) -> dict[int, list[Tile]]:
    """Give for each the tiles to try, his own first. Nobody is tried on rocks, nor farther off on any thing."""
    owned = (original.neutral, original.ownerless, *(player.objects for player in original.players))
    things = [thing for each in owned for thing in each if not left_out(thing.kind)]

    def land(of: list[Object]) -> list[int]:
        return pieces(Ground("original", original.width, original.terrain, [(t.kind, t.x, t.y) for t in of]), "foot")

    piece = land(things)  # Closed where something stands.
    side = land([each for each in things if object_name(each.kind) not in BUILDINGS | WALLS])  # Cliffs and water.
    ids = {thing.id for thing in waiting}
    used = {(int(t.x), int(t.y)) for t in things if t.id not in ids}
    rocks = {(int(t.x), int(t.y)) for t in things if new_object(t.kind) == ROCK}
    taken = used | {_home(thing) for thing in waiting}

    def on(land_: list[int], tile: Tile) -> int:
        x, y = tile
        return land_[y * original.width + x] if 0 <= x < original.width and 0 <= y < original.height else CLOSED

    def spare(home: Tile, places: list[Tile]) -> Tile | None:
        """Give a free tile near the own one, on the same side of cliffs and water, not behind a wall if it can."""
        around = [(home[0] + a, home[1] + b) for a in range(-NEAR, NEAR + 1) for b in range(-NEAR, NEAR + 1)]
        own = on(side, home)
        sides = {own} if own != CLOSED else {on(side, each) for each in around if _apart(home, each) == 1} - {CLOSED}
        free = [tile for tile in around if tile not in taken and on(piece, tile) != CLOSED and on(side, tile) in sides]
        return min(
            free,
            key=lambda tile: (
                on(piece, home) not in {CLOSED, on(piece, tile)},
                any(_apart(tile, each) < CLEAR for each in places),
                _apart(home, tile),
                abs(tile[0] - home[0]) + abs(tile[1] - home[1]),
                tile,
            ),
            default=None,
        )

    found = dict[int, list[Tile]]()
    for thing in waiting:
        home = _home(thing)
        if home in rocks:
            home = spare(home, []) or home
            taken.add(home)
        found[thing.id] = [home]
    # In turns, so that everybody has one before anybody has a second.
    for _ in range(SPARES):
        for places in found.values():
            if tile := spare(places[0], places):
                places.append(tile)
                taken.add(tile)
    return found


def _on(trigger: Trigger, player: int, tile: Tile, *, nobody: bool) -> None:
    x, y = tile
    _ = trigger.new_condition.objects_in_area(
        quantity=1, source_player=player, area_x1=x, area_y1=y, area_x2=x, area_y2=y, inverted=int(nobody)
    )


def stands_up(scenario: Scenario, person: int, players: list[int], thing: Object, places: list[Tile]) -> list[Trigger]:
    """Write the triggers that make one of them for the person, off at first. Give those that a camp switches on.

    The first waits while anybody stands on the tile: several units made on one tile gave one (F-0005).
    """
    kind = new_object(thing.kind)
    name = f"{object_name(thing.kind)} at {places[0]}"

    def trigger(what: str) -> Trigger:
        made = new_trigger(scenario, f"{name} {what}")
        made.enabled = False
        return made

    def create(at: Trigger, tile: Tile) -> None:
        _ = at.new_effect.create_object(
            source_player=person, object_list_unit_id=kind, location_x=tile[0], location_y=tile[1]
        )

    first = trigger("stands up")
    for player in players:
        _on(first, player, places[0], nobody=True)
    create(first, places[0])
    # The triggers run in the order in which they are written. Each `came` follows the one that makes him, so that it
    # sees him before he has walked off.
    came, late = list[Trigger](), list[Trigger]()
    for number in range(1, len(places)):
        came.append(trigger(f"stands up: came, try {number}"))
        late.append(trigger(f"stands up: try {number + 1}"))
    for number, (seen, next_) in enumerate(zip(came, late, strict=True)):
        _on(seen, person, places[number], nobody=False)
        _ = seen.new_effect.deactivate_trigger(trigger_id=next_.trigger_id)
        _ = next_.new_condition.timer(timer=NEXT if number else LATE)
        _on(next_, person, places[number], nobody=True)
        _on(next_, person, places[number + 1], nobody=True)
        _ = next_.new_effect.deactivate_trigger(trigger_id=first.trigger_id)
        create(next_, places[number + 1])
        if number + 1 < len(late):
            _ = next_.new_effect.activate_trigger(trigger_id=came[number + 1].trigger_id)
            _ = next_.new_effect.activate_trigger(trigger_id=late[number + 1].trigger_id)
    return [first, *came[:1], *late[:1]]
