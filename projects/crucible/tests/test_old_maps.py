"""A map of the old dials stays the map that it was: a stored roll holds only its seed."""

import hashlib

import pytest

from crucible.maps import make

# Read from the maps of before the levels came.
OLD = [
    (make.Spec(1), "c57600f8b0135e80"),
    (
        make.Spec(5, "arabia", (1, 1, 2, 2), {"mines": "rich", "food": "hunting", "start": "stone", "ponds": "ponds"}),
        "86580c1ec62f4b64",
    ),
    (make.Spec(4, "golden-pit", (1, 2, 3), {"middle": "wood"}), "bfa6fae2258961cd"),
    (make.Spec(7, "black-forest", (1, 2), {"ways": "3", "prey": "bushes"}), "818477dad22b79ce"),
]


@pytest.mark.parametrize(("spec", "was"), OLD, ids=[spec.archetype for spec, _ in OLD])
def test_an_old_spec_gives_the_map_that_it_gave(spec: make.Spec, was: str) -> None:
    field = make.make(spec)
    things = repr([(t.kind.value, t.x, t.y, t.player) for t in field.things])
    assert hashlib.sha256(things.encode() + field.ground + field.heights).hexdigest()[:16] == was
