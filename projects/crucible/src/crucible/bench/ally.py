"""Records that a person saw an ally get the part of a version that is for him. Only this writes `allies.json`."""

import json
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from crucible.civs.load import Catalogue, ally_records
from crucible.civs.model import AllySeen
from crucible.give.allied import given_to_allies
from crucible.give.take import effects_of


class NoTeamPartError(Exception):
    """The version gives an ally nothing, so there is nothing to have seen."""


def write(catalogue: Catalogue, data: Path, name: str, match: str, saw: str) -> None:
    """Keep the yes for `name`, a "key:version", with the digest of what the ally gets now."""
    key, _, version = name.partition(":")
    given = given_to_allies(catalogue, effects_of(catalogue.piece(key), version))
    if not given:
        raise NoTeamPartError(f"{name} has no part for the allies.")
    date = datetime.now(UTC).date().isoformat()
    found = ally_records(data) | {name: AllySeen(match, saw, given, catalogue.game, date)}
    text = json.dumps({each: asdict(seen) for each, seen in found.items()}, indent=1, sort_keys=True)
    _ = (data / "allies.json").write_text(text + "\n", encoding="utf-8")
