"""What Divide and Pit share: the starts keep less of what the middle holds, and only of that."""

import math

import pytest
from feature_maps import of, within

from crucible.field import Field, Kind


def _outside(field: Field, kind: Kind) -> int:
    """Count what lies away from the middle of the map: at the starts and on the open land."""
    middle = (field.size / 2, field.size / 2)
    return sum(t.kind is kind and math.dist((t.x, t.y), middle) > 0.3 * field.size for t in field.things)


@pytest.mark.parametrize(
    ("kind", "dials", "scarce"),
    [
        ("pit", {"centre": "gold"}, Kind.GOLD),
        ("pit", {"centre": "stone"}, Kind.STONE),
        ("pit", {"centre": "wood"}, Kind.TREE),
        ("divide", {"band": "gold"}, Kind.GOLD),
        ("divide", {"band": "forest"}, Kind.TREE),
    ],
)
def test_only_the_resource_of_the_feature_is_very_low_at_the_starts(
    kind: str, dials: dict[str, str], scarce: Kind
) -> None:
    plain = of(kind, **{next(iter(dials)): "cliffs" if kind == "divide" else "mountain"})
    field = of(kind, **dials)
    for each in (Kind.GOLD, Kind.STONE):
        if each is not scarce:
            assert sum(t.kind is each for t in field.things) == sum(t.kind is each for t in plain.things)
    if scarce is Kind.TREE:
        # A band lies far from the starts, a pit not so far.
        at_starts = [
            sum(within(each, each.start(p), Kind.TREE, 26) for p in each.players())
            if kind == "divide"
            else _outside(each, Kind.TREE)
            for each in (field, plain)
        ]
        assert at_starts[0] < 0.75 * at_starts[1]
        return
    # One map may hold a few hundred trees more than another by chance.
    shape = "cliffs" if kind == "divide" else "mountain"
    trees = [
        sum(_outside(of(kind, seed=seed, **chosen), Kind.TREE) for seed in range(3))
        for chosen in (dials, {next(iter(dials)): shape})
    ]
    assert trees[0] > 0.75 * trees[1]
    for player in field.players():
        assert within(field, field.start(player), scarce, 17) < within(plain, plain.start(player), scarce, 17)


def test_a_rolled_level_still_counts_beside_a_feature() -> None:
    low, high = (of("pit", centre="gold", stone=level) for level in ("low", "high"))
    assert sum(t.kind is Kind.STONE for t in low.things) < sum(t.kind is Kind.STONE for t in high.things)


@pytest.mark.parametrize("kind", ["divide", "pit"])
def test_most_of_the_resource_lies_in_the_feature(kind: str) -> None:
    field = of(kind, **{"band" if kind == "divide" else "centre": "gold"})
    total = sum(t.kind is Kind.GOLD for t in field.things)
    at_home = sum(within(field, field.start(p), Kind.GOLD, 17) for p in field.players())
    assert at_home < total / 3
