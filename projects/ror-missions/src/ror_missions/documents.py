"""Keeps the rules documents: the command writes the facts in them, and people write the rest."""

import hashlib
import re
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from ror_missions.allowed import wonder_builders
from ror_missions.campaigns import Mission
from ror_missions.goals import label, you
from ror_missions.kept import load
from ror_missions.ranges import longest_range, outranging
from ror_missions.rules import facts_for_rules
from ror_missions.tree import trunks

START = "<!-- Facts, made by `ror-missions rules`. Do not edit them. Check: {} -->"
END = "<!-- End of the facts. The rest is written by hand. -->"
FACTS = re.compile(r"<!-- Facts, .* Check: (?P<digest>\w+) -->\n(?P<facts>.*?)" + re.escape(END), re.DOTALL)
INDEX = "README.md"
INDEX_START = "<!-- The missions, made by `ror-missions rules`. Do not edit them. -->"
MISSIONS = re.compile(re.escape(INDEX_START) + r".*?" + re.escape(END), re.DOTALL)
TREE_START = "<!-- The tree, made by `ror-missions rules`. Do not edit it. -->"
TREE_TABLE = re.compile(re.escape(TREE_START) + r".*?" + re.escape(END), re.DOTALL)
WONDERS_START = "<!-- The Wonders, made by `ror-missions rules`. Do not edit them. -->"
WONDERS = re.compile(re.escape(WONDERS_START) + r".*?" + re.escape(END), re.DOTALL)
RANGES_START = "<!-- The ranges, made by `ror-missions rules`. Do not edit them. -->"
RANGES = re.compile(re.escape(RANGES_START) + r".*?" + re.escape(END), re.DOTALL)
STATUSES = ("not written", "proposed", "approved", "built", "played")
STATUS = re.compile(rf"^Status: ({'|'.join(STATUSES)})$", re.MULTILINE)
BY_HAND = """
### Differences from the original

None known.

## 4. Intended behaviour

Status: not written

## 5. Open doubts and known faults

None known.
"""


class DamagedDocumentError(Exception):
    """A document lost a part that the command needs."""


@dataclass(frozen=True)
class Page:
    """A rules document as it should be."""

    path: Path
    text: str

    def is_right(self) -> bool:
        return self.path.is_file() and self.path.read_text(encoding="utf-8") == self.text


def _slug(name: str) -> str:
    return "-".join(re.findall(r"[a-z0-9]+", name.casefold().replace("'", "")))


def campaign_slug(campaign: str) -> str:
    """Name the folder of a campaign: its name up to the first comma."""
    return _slug(campaign.partition(",")[0])


def _path(mission: Mission) -> Path:
    return Path(campaign_slug(mission.campaign), f"{mission.number}-{_slug(mission.title)}.md")


def _digest(facts: str) -> str:
    return hashlib.sha256(facts.encode()).hexdigest()[:16]


def facts_are_untouched(text: str) -> bool:
    """See without the game whether somebody changed the facts of a document by hand."""
    found = FACTS.search(text)
    return found is not None and found["digest"] == _digest(found["facts"])


def page(mission: Mission, folder: Path) -> Page:
    """Make the document of a mission. What people wrote in it stays."""
    path = folder / _path(mission)
    name = f"{campaign_slug(mission.campaign)}-{mission.number}"
    facts = "\n" + "\n".join(facts_for_rules(mission, name)) + "\n\n"
    made = f"{START.format(_digest(facts))}\n{facts}{END}"
    if not path.is_file():
        head = f"# {mission.title}\n\n[{mission.campaign}](../{INDEX}), mission {mission.number}.\n\n"
        return Page(path, f"{head}{made}\n{BY_HAND}")
    old = path.read_text(encoding="utf-8")
    text, count = FACTS.subn(lambda _: made, old)
    if count != 1:
        raise DamagedDocumentError(f"{path} has lost the lines around its facts.")
    return Page(path, text)


def _status(path: Path) -> str:
    found = STATUS.search(path.read_text(encoding="utf-8"))
    if found is None:
        raise DamagedDocumentError(f"{path} has no line `Status:` with one of: {', '.join(STATUSES)}.")
    return found[1]


def _rows(missions: Iterable[Mission], folder: Path) -> Iterator[str]:
    campaign = ""
    for mission in missions:
        if mission.campaign != campaign:
            campaign = mission.campaign
            yield from ("", f"### {campaign}", "", "| | Mission | Facts | Behaviour |", "|---|---|---|---|")
        path = _path(mission)
        if (folder / path).is_file():
            title, facts, status = f"[{mission.title}]({path.as_posix()})", "done", _status(folder / path)
        else:
            title, facts, status = mission.title, "no", "not written"
        yield f"| {mission.number} | {title} | {facts} | {status} |"


def _wonders(missions: Iterable[Mission]) -> Iterator[str]:
    yield "| Mission | Who may build a Wonder |"
    yield "|---|---|"
    for mission in missions:
        original = load(mission)
        person = you(original)
        names = ["you" if player is person else label(player) for player in wonder_builders(original)]
        if names:
            yield f"| [{mission.title}]({_path(mission).as_posix()}) | {', '.join(names)} |"


def _outranged(missions: Iterable[Mission]) -> Iterator[str]:
    yield "| Mission | Your longest range | On the map at the start | Can train them in his first age |"
    yield "|---|---|---|---|"
    for mission in missions:
        original = load(mission)
        person = you(original)
        found = outranging(original, person)
        if found:
            here = "; ".join(f"{label(player)}: {', '.join(kinds)}" for player, kinds, _ in found if kinds)
            trains = "; ".join(f"{label(player)}: {', '.join(kinds)}" for player, _, kinds in found if kinds)
            link = f"[{mission.title}]({_path(mission).as_posix()})"
            yield f"| {link} | {longest_range(person)} | {here or 'nobody'} | {trains or 'nobody'} |"


def index(missions: Sequence[Mission], folder: Path) -> Page:
    """Make the page that lists all missions with their status, and holds the tree."""
    path = folder / INDEX
    old = path.read_text(encoding="utf-8")
    made = "\n".join([INDEX_START, *_rows(missions, folder), "", END])
    text, count = MISSIONS.subn(lambda _: made, old)
    table = "\n".join([TREE_START, "", *trunks(), "", END])
    text, tables = TREE_TABLE.subn(lambda _: table, text)
    allowed = "\n".join([WONDERS_START, "", *_wonders(missions), "", END])
    text, lists = WONDERS.subn(lambda _: allowed, text)
    ranges = "\n".join([RANGES_START, "", *_outranged(missions), "", END])
    text, outranged = RANGES.subn(lambda _: ranges, text)
    if (count, tables, lists, outranged) != (1, 1, 1, 1):
        raise DamagedDocumentError(
            f"{path} has lost the lines around its missions, its tree, its Wonders or its ranges."
        )
    return Page(path, text)
