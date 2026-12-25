"""The two files that a match leaves: the one of our script, and the recording."""

import struct

import pytest
from invented_game import head, recorded, start_record, state_record, units_record

from matches import recording, state

START = start_record((1, 13), -1, 900)


def test_the_leader_is_not_the_winner():
    found = state.read(START + state_record(0, 2) + units_record(0, 1) + state_record(1, 2))
    assert (found.ended, found.winner, found.victor) == (False, None, 2)
    assert found.start == state.Start(4242, -1, 900, (1, 13), 7)


def test_the_last_record_names_the_winner():
    found = state.read(START + state_record(0, 1) + state_record(1, 1) + state_record(1, 2, over=True))
    assert (found.ended, found.winner, found.missing, found.cut) == (True, 2, 0, False)


def test_a_declared_winner_at_the_limit_is_no_winner():
    found = state.read(START + state_record(0, 1) + head(1004, 1, 1) + state_record(1, 1, over=True))
    assert (found.ended, found.limit_reached, found.winner) == (True, True, None)


def test_missing_seconds_are_counted():
    assert state.read(START + state_record(0, 1) + state_record(3, 1)).missing == 2


@pytest.mark.parametrize("last", [START, state_record(1, 1), units_record(1, 1)])
def test_a_record_that_is_half_written_is_left_out(last: bytes):
    whole = state_record(0, 1)
    for size in range(1, len(last)):
        found = state.read(whole + last[:size])
        assert (list(found.seconds), found.start, found.cut) == ([0], None, True)


def test_an_unknown_record_or_version_is_refused():
    with pytest.raises(state.StateError, match="kind 7"):
        _ = state.read(START + head(7, 0, 0))
    with pytest.raises(state.StateError, match="version 4"):
        _ = state.read(start_record((1, 2), 0, 0, version=4))


def test_a_file_from_before_the_mark_can_still_be_read():
    found = state.read(start_record((1, 13), -1, 900, version=2) + state_record(0, 1))
    assert found.start == state.Start(4242, -1, 900, (1, 13), None)
    assert not found.cut


def test_the_other_player_won_when_one_resigned():
    assert recording.read(recorded(5000, 1)) == recording.Recording(((1, 5000),), 5000, complete=True)
    assert recording.read(recorded(5000, 1)).winner == 2
    assert recording.read(recorded(5000, None)).winner is None


def test_the_orders_of_the_computer_players_are_counted():
    assert recording.read(recorded(5000, 1)).computer_orders == 0
    assert recording.read(recorded(5000, 1, computer_orders=3)).computer_orders == 3


def test_a_recording_that_still_grows_is_not_complete():
    whole = recorded(5000, 1)
    assert not recording.read(recorded(5000, 1, complete=False)).complete
    assert not recording.read(whole[:-20]).complete


def test_other_operations_are_jumped_over():
    begin = recorded(1000, None, complete=False)
    view = struct.pack("<I2fI", 3, 1.5, 2.5, 0)
    chat = struct.pack("<3I", 4, 0, 5) + b"hello"
    other = struct.pack("<IIB", 1, 3, 103) + bytes(2) + bytes(4)
    small_checksum = struct.pack("<3I", 2, 500, 0) + bytes(24)
    checksum = struct.pack("<3I", 2, 500, 0) + bytes(12) + struct.pack("<I", 9) + bytes(340)
    chapter_at = len(begin + view + chat + other + small_checksum + checksum)
    chapter = struct.pack("<2I", chapter_at + 30, 0) + b"text of a computer pla"
    end = recorded(1000, 2)[len(begin) :]
    found = recording.read(begin + view + chat + other + small_checksum + checksum + chapter + end)
    assert found == recording.Recording(((2, 2000),), 2000, complete=True)


def test_the_header_is_never_unpacked():
    """Its text belongs to other people's AIs. The reader works although the header cannot be unpacked."""
    found = recording.read(recorded(5000, 1))
    assert "computer player" not in repr(found)


def test_another_form_is_refused():
    whole = bytearray(recorded(5000, 1))
    whole[8 + 25 + 28] = 1
    with pytest.raises(recording.RecordingError, match="newer kind"):
        _ = recording.read(bytes(whole))
    with pytest.raises(recording.RecordingError, match="operation 5"):
        _ = recording.read(recorded(5000, None, complete=False) + struct.pack("<I", 5))
