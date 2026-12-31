"""What every record of a save has: the keys of its place in the file that this build does not know.

They are part of the record, so `replace` keeps them and they go where it goes. A record that is built anew from an old
one drops them, so change one by `replace`.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True, kw_only=True)
class Record:
    """One record of a save. Two that differ only in what is not known are equal."""

    unknown: Mapping[str, object] = field(default_factory=dict[str, object], compare=False, repr=False)
