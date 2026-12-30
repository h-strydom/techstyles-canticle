"""What the command says about what it found."""

from collections import Counter
from collections.abc import Iterator
from pathlib import Path

from userfolder.bank import Record
from userfolder.items import Found
from userfolder.kinds import Kind

TITLES = {Kind.SCENARIOS: "Scenarios", Kind.CAMPAIGNS: "Campaigns", Kind.DATAMODS: "Data mods"}
SUBSCRIBED = "Subscribed mods are not touched. To get rid of one, unsubscribe it in the game under Mods:"


def _values(count: int) -> str:
    return f"{count} value{'' if count == 1 else 's'}"


def listing(profile: Path, found: Found, records: list[Record]) -> Iterator[str]:
    """Say what would be moved, with names and counts, and what is left alone."""
    for kind, title in TITLES.items():
        items = [item for item in found.items if item.kind is kind]
        if items:
            yield f"{title}: {len(items)}"
            yield from (f"  {item.path.relative_to(profile).as_posix()}" for item in items)
    if records:
        yield f"Campaign banks: {_values(len(records))}"
        campaigns = Counter(record.campaign for record in records)
        yield from (f"  {campaign}: {_values(count)}" for campaign, count in sorted(campaigns.items()))
    if found.subscribed:
        yield SUBSCRIBED
        yield from (f"  {name}" for name in found.subscribed)
    yield from (f"Left alone, because it leads elsewhere: {link}" for link in found.links)
