"""What the command says about what it found."""

from collections import Counter
from collections.abc import Collection, Iterator
from pathlib import Path

from userfolder.bank import Record
from userfolder.items import Found
from userfolder.kinds import Kind

TITLES = {Kind.SCENARIOS: "Scenarios", Kind.CAMPAIGNS: "Campaigns", Kind.DATAMODS: "Data mods"}
SUBSCRIBED = "Subscribed mods are not touched. To get rid of one, unsubscribe it in the game under Mods:"


def _values(count: int) -> str:
    return f"{count} value{'' if count == 1 else 's'}"


def _by_campaign(records: Collection[Record]) -> list[tuple[str, int]]:
    return sorted(Counter(record.campaign for record in records).items())


def left_alone(official: Collection[Record], unknown: Collection[Record]) -> Iterator[str]:
    """Name the saved values that stay, and the word that takes them too."""
    if official:
        yield f"Saved choices of the game's own campaigns are left alone: {len(official)} (--official takes them too)"
    if unknown:
        named = ", ".join(f"{campaign} ({_values(count)})" for campaign, count in _by_campaign(unknown))
        yield f"Left alone, because no campaign of this name is here: {named} (--unknown takes them too)"


def listing(profile: Path, found: Found, records: Collection[Record]) -> Iterator[str]:
    """Say what would be moved, with names and counts, and what is left alone."""
    for kind, title in TITLES.items():
        items = [item for item in found.items if item.kind is kind]
        if items:
            yield f"{title}: {len(items)}"
            yield from (f"  {item.path.relative_to(profile).as_posix()}" for item in items)
    if records:
        yield f"Campaign banks: {_values(len(records))}"
        yield from (f"  {campaign}: {_values(count)}" for campaign, count in _by_campaign(records))
    if found.subscribed:
        yield SUBSCRIBED
        yield from (f"  {name}" for name in found.subscribed)
    yield from (f"Left alone, because it leads elsewhere: {link}" for link in found.links)
