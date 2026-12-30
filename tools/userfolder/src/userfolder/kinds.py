"""The kinds of things that can be cleared."""

from enum import StrEnum


class Kind(StrEnum):
    """One kind, named as it is typed on the command line."""

    SCENARIOS = "scenarios"
    CAMPAIGNS = "campaigns"
    DATAMODS = "datamods"
    BANKS = "banks"
