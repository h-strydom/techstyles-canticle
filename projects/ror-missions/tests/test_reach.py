"""Checks the ways on small maps that one can read as a picture."""

from ror_missions.reach import Ground, changed_ways

GRASS, WATER, BEACH, FORD = 0, 1, 2, 4
WIDTH = 12
OAK, OAK_OF_ROME, FARM = 365, 411, 50


def _map(*rows: tuple[int, int]) -> bytes:
    """Make a map out of rows: how many, and of which ground."""
    return b"".join(bytes([kind]) * WIDTH * count for count, kind in rows)


def _ways(old: bytes, new: bytes | None = None, *, before: list[int] | None = None, after: int = 0) -> list[str]:
    """Compare two maps with a row of things across the middle."""

    def row(kind: int) -> list[tuple[int, float, float]]:
        return [(kind, x + 0.5, 4.5) for x in range(WIDTH)]

    return changed_ways(
        Ground("original", WIDTH, old, [each for kind in before or [] for each in row(kind)]),
        Ground("rome", WIDTH, new or old, row(after) if after else []),
    )


def test_the_same_map_has_the_same_ways() -> None:
    river = _map((4, GRASS), (1, WATER), (4, GRASS))
    assert _ways(river) == []
    assert _ways(_map((9, GRASS)), before=[OAK], after=OAK_OF_ROME) == []
    assert _ways(_map((9, GRASS)), before=[FARM]) == []


def test_finds_a_ford_that_is_gone_and_one_that_is_new() -> None:
    river, ford = _map((4, GRASS), (1, WATER), (4, GRASS)), _map((4, GRASS), (1, FORD), (4, GRASS))
    assert _ways(ford, river) == ["cut off on foot: pieces of [48, 48] tiles were one"]
    assert _ways(river, ford) == ["joined on foot: pieces of [48, 48] tiles were apart"]


def test_finds_things_that_only_one_game_puts_in_the_way() -> None:
    """The rocks of the first table closed 17 of the 61 missions, and nothing said so."""
    field = _map((9, GRASS))
    assert _ways(field, after=OAK_OF_ROME) == ["cut off on foot: pieces of [48, 48] tiles were one"]
    assert _ways(field, before=[OAK]) == ["joined on foot: pieces of [48, 48] tiles were apart"]


def test_ships_of_return_of_rome_cross_a_beach() -> None:
    lakes = _map((4, WATER), (1, BEACH), (4, WATER))
    assert _ways(lakes) == ["joined by ship: pieces of [48, 48] tiles were apart"]


def test_a_small_pocket_is_no_piece() -> None:
    corner = _map((7, GRASS), (1, WATER), (1, GRASS))
    assert _ways(_map((9, GRASS)), corner) == []
