"""Looks at the places of the pins of all campaigns: none lies on another, and all are on the page."""

from itertools import combinations

import pytest
from PIL import Image

from ror_missions.documents import campaign_slug
from ror_missions.kept import KEPT, all_missions
from ror_missions.mod import PIN, Campaign, placed
from ror_missions.screens import screen_of
from ror_missions.spread import FROM_THE_EDGE, Placed, from_the_edge, overlap, spread

MISSIONS = tuple(all_missions(KEPT))
TITLES = tuple(dict.fromkeys(mission.campaign for mission in MISSIONS))


@pytest.mark.parametrize("title", TITLES)
def test_no_pin_lies_on_another(title: str) -> None:
    slug = campaign_slug(title)
    screen = screen_of(slug)
    with Image.open(KEPT / "maps" / f"{slug}-{screen['map']}.webp") as chart:
        size = chart.size
    missions = tuple(mission for mission in MISSIONS if mission.campaign == title)
    pins = placed(Campaign(title, missions, ()), screen, size)
    assert len(pins) == len(missions)
    assert [overlap(one, other) for one, other in combinations(pins, 2) if overlap(one, other)] == []
    assert all(from_the_edge(pin.centre) >= pin.size * FROM_THE_EDGE for pin in pins)


def _pin(x: float, y: float) -> Placed:
    return Placed((x, y), PIN, (0, PIN), 200)


def test_who_lies_alone_stays() -> None:
    pins = [_pin(1500, 900), _pin(2100, 900)]
    assert spread(pins) == pins


def test_two_on_one_place_part_the_shorter_way() -> None:
    one, other = spread([_pin(1800, 1000), _pin(1850, 1010)])
    assert one.centre[1] == 1000
    assert other.centre[1] == 1010
    assert one.centre[0] < 1800
    assert other.centre[0] > 1850


def test_a_pin_outside_comes_back_on_the_page() -> None:
    (pin,) = spread([_pin(3700, 100)])
    assert from_the_edge((3700, 100)) < 0
    assert from_the_edge(pin.centre) >= PIN * FROM_THE_EDGE
