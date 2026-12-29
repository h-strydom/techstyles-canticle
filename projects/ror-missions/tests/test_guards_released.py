"""A guard who was marked before those who never leave had come is free again when they stand (yellow of the Raid)."""

from script_model.opponents import opponent
from script_model.play import play
from script_model.state import Assumptions


def test_yellow_of_the_raid_sends_his_third_wave_on_easy() -> None:
    record = play(opponent("reign-of-the-hittites-2.3"), "standard", Assumptions())
    assert len([each for each in record.left if each.group == "wave"]) >= 3
