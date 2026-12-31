from pathlib import Path

import pytest

from canticle.parts import State, Thing
from canticle.status import described, old_copies, table

PLAIN = Thing("Ascent of Egypt")
ONLINE = Thing("Reign of the Hittites", published=True)
ROUGH = Thing("Ave Caesar", finished=False)


@pytest.mark.parametrize(
    ("state", "has", "lacks"),
    [
        (State(PLAIN), ["not installed"], ["mod site"]),
        (State(PLAIN, here=True, ours=True, version="7"), ["version 7"], ["not"]),
        (State(PLAIN, here=True, ours=True), ["installed here"], ["version"]),
        (State(PLAIN, here=True), ["did not install"], []),
        (State(ONLINE), ["not installed", "not subscribed"], []),
        (State(ONLINE, subscribed=True), ["subscribed"], ["not ", "twice"]),
        (State(ONLINE, here=True, ours=True, subscribed=True), ["installed", "twice"], ["not "]),
        (State(ONLINE, here=True, ours=True, version="7"), ["version 7", "not subscribed"], ["twice"]),
    ],
)
def test_says_where_a_campaign_stands(state: State, has: list[str], lacks: list[str]) -> None:
    said = described(state)
    assert all(word in said for word in has)
    assert not any(word in said for word in lacks)


def test_unfinished_that_are_nowhere_share_a_line() -> None:
    states = [State(PLAIN), State(ROUGH), State(Thing("Crete", finished=False))]
    lines = table(states)
    assert len(lines) == 2
    assert "Ave Caesar, Crete" in lines[1]
    here = table([State(ROUGH, here=True, ours=True)])
    assert "unfinished" in here[0]


def test_the_copies_that_are_kept_aside_are_counted_and_measured(tmp_path: Path) -> None:
    assert old_copies(tmp_path) == []
    for number in ("1", "2"):
        mod = tmp_path / "canticle-kept" / number / "Yamato"
        mod.mkdir(parents=True)
        _ = (mod / "data").write_bytes(b"x" * 1_000_000)
    (line,) = [each for each in old_copies(tmp_path) if each]
    assert line.startswith("2 ")
    assert "2.0 MB" in line


def test_a_campaign_for_testing_has_its_own_line_also_when_it_is_nowhere() -> None:
    lines = table([State(Thing("Crete", finished=False)), State(Thing("Ave Caesar", finished=False, testing=True))])
    assert any("Ave Caesar" in line and "for testing" in line for line in lines)
