"""A map of the old dials changes only on purpose: a stored roll holds only its seed."""

import hashlib

import pytest

from crucible.maps import make

# Read on 2027-01-01, when Relics, fish and far larger steps of the dials came by the player's word.
OLD = [
    (make.Spec(1), "ccfc99b7986f2197"),
    (
        make.Spec(5, "arabia", (1, 1, 2, 2), {"mines": "rich", "food": "hunting", "start": "stone", "ponds": "ponds"}),
        "a2a369209172ca71",
    ),
    (make.Spec(4, "golden-pit", (1, 2, 3), {"middle": "wood"}), "0bafc7c4f1612637"),
    (make.Spec(7, "black-forest", (1, 2), {"ways": "3", "prey": "bushes"}), "cbb99c91322912be"),
]


@pytest.mark.parametrize(("spec", "was"), OLD, ids=[spec.archetype for spec, _ in OLD])
def test_an_old_spec_gives_the_map_that_it_gave(spec: make.Spec, was: str) -> None:
    field = make.make(spec)
    things = repr([(t.kind.value, t.x, t.y, t.player) for t in field.things])
    assert hashlib.sha256(things.encode() + field.ground + field.heights).hexdigest()[:16] == was
