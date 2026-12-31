"""A group that the words of an upgrade shorten is spelled out beside it, once."""

from crucible.melee.save import Save
from crucible.screen.store import glory_store


def _spelled(name: str) -> tuple[str, ...]:
    return next(each for each in glory_store(Save(), sample=True).upgrades if each.name == name).spelled


def test_the_panel_names_the_four_military_buildings_once() -> None:
    [line] = _spelled("Camp Builders")

    assert all(each in line for each in ("Archery Ranges", "Barracks", "Siege Workshops", "Stables"))


def test_an_upgrade_that_shortens_no_group_spells_none_out() -> None:
    assert not _spelled("Full Granary")
