"""Finds the scenarios, campaigns and data mods in the player's folder. It changes nothing."""

from collections.abc import Iterator
from dataclasses import dataclass, field
from itertools import pairwise
from pathlib import Path

from userfolder.kinds import Kind
from userfolder.links import below, entries, files, is_link

SCENARIO_ENDINGS = frozenset({".aoe2scenario", ".scx", ".scn"})
CAMPAIGN_ENDINGS = frozenset({".aoe2campaign", ".cpx", ".cpn"})


@dataclass(frozen=True)
class Item:
    """A file or folder that can be moved out."""

    kind: Kind
    path: Path


@dataclass
class Found:
    """What is there of the kinds that were asked for."""

    items: list[Item] = field(default_factory=list)
    subscribed: list[str] = field(default_factory=list)  # Names only: the game would bring them back.
    links: list[Path] = field(default_factory=list)  # Left alone.


def _common_folders(profile: Path) -> Iterator[tuple[str, ...]]:
    """Give the parts that lead to each `_common` folder: that of AoE2 DE, and one for each mode."""
    yield ("resources", "_common")
    for mode in entries(profile / "modes"):
        yield ("modes", mode.name, "resources", "_common")


def _scenarios(folder: Path, found: Found) -> None:
    for each in entries(folder):
        if is_link(each):
            found.links.append(each)
        elif each.is_dir():
            _scenarios(each, found)
        elif each.suffix.lower() in SCENARIO_ENDINGS:
            found.items.append(Item(Kind.SCENARIOS, each))


def _campaigns(folder: Path, found: Found) -> None:
    for each in entries(folder):
        if is_link(each):
            found.links.append(each)
        else:
            found.items.append(Item(Kind.CAMPAIGNS, each))


def _is_data(mod: Path, file: Path) -> bool:
    parts = [part.lower() for part in file.relative_to(mod).parts]
    return file.suffix.lower() == ".dat" or ("_common", "dat") in pairwise(parts)


def _held(mod: Path) -> set[Kind]:
    """Say what a mod holds. One with game data is a data mod, whatever else it has."""
    held: set[Kind] = set()
    for file in files(mod):
        if _is_data(mod, file):
            held.add(Kind.DATAMODS)
        if file.suffix.lower() in CAMPAIGN_ENDINGS:
            held.add(Kind.CAMPAIGNS)
        if file.suffix.lower() in SCENARIO_ENDINGS:
            held.add(Kind.SCENARIOS)
    return held


def _local_mods(profile: Path, kinds: frozenset[Kind], found: Found) -> None:
    folder = below(profile, "mods", "local")
    if folder is None and (profile / "mods" / "local").is_dir():
        found.links.append(profile / "mods" / "local")
    for mod in entries(folder) if folder else []:
        if is_link(mod):
            found.links.append(mod)
            continue
        held = _held(mod)
        # A mod with scenarios alone stays: it is neither a data mod nor a campaign.
        kind = next((each for each in (Kind.DATAMODS, Kind.CAMPAIGNS) if each in held), None)
        if kind and kind in kinds:
            found.items.append(Item(kind, mod))


def find(profile: Path, kinds: frozenset[Kind]) -> Found:
    """Look for these kinds in the player's folder.

    Args:
        profile: the folder with the long number.
        kinds: what to look for. Banks are no files of their own, see `bankfile`.

    Returns:
        What can be moved, what is subscribed, and the links that are left alone.
    """
    found = Found()
    for common in _common_folders(profile):
        for kind, name, take in ((Kind.SCENARIOS, "scenario", _scenarios), (Kind.CAMPAIGNS, "campaign", _campaigns)):
            if kind not in kinds:
                continue
            if folder := below(profile, *common, name):
                take(folder, found)
            elif (profile.joinpath(*common, name)).is_dir():
                found.links.append(profile.joinpath(*common, name))
    _local_mods(profile, kinds, found)
    subscribed = entries(profile / "mods" / "subscribed")
    found.subscribed = [mod.name for mod in subscribed if mod.is_dir() and _held(mod) & kinds]
    return found
