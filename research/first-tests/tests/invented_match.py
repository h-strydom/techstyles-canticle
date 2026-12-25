"""Invented matches. All numbers in them are made up."""

from first_tests.evidence import Played
from matches.state import Record, Value


def played(*records: tuple[str, tuple[Value, ...]], speed: int = 2, notes: tuple[str, ...] = ()) -> Played:
    gap = ("gap", (33, 10))
    return Played("invented-001", speed, notes, tuple(Record(0, 0, name, values) for name, values in (gap, *records)))
