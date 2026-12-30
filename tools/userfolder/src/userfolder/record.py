"""The list in each dated folder of what was moved there, and from where."""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import cast

from userfolder.bank import Record

HOME = "canticle-cleared"  # In the player's folder. The game reads nothing there.
LIST = "moved.json"
DONE = "put-back.json"  # The name of the list once a run is put back. It names what could not come back.
BEFORE = "Player.nfp.before"


@dataclass
class Moved:
    """What one run took out."""

    paths: list[str] = field(default_factory=list)  # From the player's folder, with forward slashes.
    campaigns: list[str] = field(default_factory=list)  # Ours that this run keeps `git take` from bringing back.
    banks: list[Record] = field(default_factory=list)

    def close(self, folder: Path) -> None:
        """Keep this as what is left of a run that was put back."""
        self.save(folder)
        _ = (folder / LIST).replace(folder / DONE)

    def save(self, folder: Path) -> None:
        """Write the list into its folder."""
        _ = (folder / LIST).write_text(json.dumps(asdict(self), indent=1) + "\n", encoding="utf-8")


def load(folder: Path) -> Moved:
    """Read the list of a folder, that of a closed run too."""
    file = folder / LIST if (folder / LIST).is_file() else folder / DONE
    found = cast("dict[str, list[object]]", json.loads(file.read_text(encoding="utf-8")))
    return Moved(
        cast("list[str]", found["paths"]),
        cast("list[str]", found["campaigns"]),
        [Record(**each) for each in cast("list[dict[str, str | int]]", found["banks"])],  # pyright: ignore[reportArgumentType] we wrote it
    )
