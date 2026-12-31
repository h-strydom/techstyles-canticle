"""Counts the tries of a map that were drawn to the end and checked."""

import pytest

from crucible.maps.land import draw


def counted(monkeypatch: pytest.MonkeyPatch) -> list[list[str]]:
    """Return a list that gets, for each try from now on, what the check had against it."""
    checked = draw.wrong
    drawn: list[list[str]] = []

    def spy(found: draw.Drawn, *, has_woods: bool) -> list[str]:
        drawn.append(checked(found, has_woods=has_woods))
        return drawn[-1]

    monkeypatch.setattr(draw, "wrong", spy)
    return drawn
