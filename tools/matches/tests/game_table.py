"""A committed plan, and a runner with an invented game."""

import json
import subprocess
from pathlib import Path
from typing import cast

from invented_game import Course, InventedGame

from matches.batch import Runner
from matches.lobby import Eyes
from matches.match import Match
from matches.pictures import References
from matches.plan import read
from matches.store import Store

PLAN = """# EXP-20260101-01: a question?

- Searched: words
- Found: nothing
- Main measure: a
- Pass: b
- Fail: c
- Undecided: d
- Stop: 2
- Review: somebody else

## Method

Play.

## Deviations
"""


def commit(folder: Path) -> None:
    for arguments in (["add", "-A"], ["-c", "user.name=a", "-c", "user.email=a@example.com", "commit", "-qm", "all"]):
        _ = subprocess.run(["git", "-C", str(folder), *arguments], check=True)


class Table:
    """A runner with an invented game, and what it wrote."""

    def __init__(self, path: Path, folder: Path, references: References, *courses: Course) -> None:
        self.path: Path = path
        self.store: Store = Store(folder)
        self.references: References = references
        self.game: InventedGame = InventedGame(list(courses))
        self.said: list[str] = []
        self.stop_at: float | None = None

    def run(self) -> bool:
        match = Match(
            game=self.game,
            eyes=Eyes(self.game, self.references, self.store.pictures()),
            store=self.store,
            batch=read(self.path),
            runner="a" * 40,
            say=self.said.append,
            time_is_over=lambda: self.stop_at is not None and self.game.seconds() > self.stop_at,
        )
        return Runner(match, self.said.append).run()

    @property
    def lines(self) -> list[dict[str, object]]:
        files = sorted(self.path.parent.glob("matches-*.jsonl"))
        return [cast("dict[str, object]", json.loads(line)) for file in files for line in file.read_text().splitlines()]
