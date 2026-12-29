"""What the played matches showed about the game, and what a match must therefore do."""

import re
from pathlib import Path
from typing import cast

import pytest
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none
from bench_matches import content, planned

from crucible.bench import reading, scenario
from crucible.bench.group import CONTROL, Chosen, choose, matches
from crucible.bench.judge import PROVEN, WRONG, judge
from crucible.bench.plan import Line, Plan, plan
from crucible.bench.result import read
from crucible.civs.load import load
from scenarios.library import opened

PALISADES = "cumans/palisade_hp:improved"  # Hit points of walls times 1.33.
INFANTRY = "goths/cheap_infantry:perfect"  # Prices of infantry times 0.7.
HEALING = "georgians/mounted_regen:improved"


def _verdict(name: str, start: float, after: float) -> str:
    """Judge a game in which every number starts at `start` and reads `after` once it is given."""
    catalogue = load()
    found = planned(catalogue, name)

    def game(line: Line, stage: int) -> float:
        return start if line.player == CONTROL or stage == 0 else after

    (said,) = judge(catalogue, found, read(content(found, game), found.mark))
    return said.what


@pytest.mark.parametrize(
    ("name", "start", "after", "verdict"),
    [
        (PALISADES, 150.0, 200.0, PROVEN),  # 199.5, as match 7 read it.
        (PALISADES, 150.0, 199.0, WRONG),
        (INFANTRY, 45.0, 32.0, PROVEN),  # 31.5
        (INFANTRY, 45.0, 31.0, WRONG),
    ],
)
def test_a_number_that_the_game_holds_whole_is_rounded_half_up(
    name: str, start: float, after: float, verdict: str
) -> None:
    assert _verdict(name, start, after) == verdict


def test_a_price_that_a_unit_does_not_have_stays_as_it_is() -> None:
    catalogue = load()
    found = planned(catalogue, INFANTRY)
    lacking = next(line.key for line in found.lines if line.key.kind == "attribute")

    def game(line: Line, stage: int) -> float:
        if line.key == lacking:
            return -1.0
        return 100.0 if line.player == CONTROL or stage == 0 else 70.0

    (said,) = judge(catalogue, found, read(content(found, game), found.mark))

    assert said.what == PROVEN


def _script(found: Plan) -> str:
    return reading.script(found, (1, 2), {1: (10, 10), 2: (80, 10)})


def test_units_are_counted_before_hurt_ones_are_made() -> None:
    """A unit that is made to see it heal would be counted too, and it can kill what was to be counted."""
    text = _script(planned(load(), "huns/scouting_horse:improved"))

    assert "xsGetObjectCount" not in text.split("void crucibleWatch")[1].split("rule ")[0]
    assert text.index("xsGetObjectCount") > text.index("rule ")  # In a step of the rule, not at the end.


def test_the_players_of_a_watching_match_do_not_fight(tmp_path: Path) -> None:
    found = planned(load(), HEALING)
    path = tmp_path / "match.aoe2scenario"

    scenario.write(load(), found, path)

    players = opened(path).player_manager.players
    one, two = sorted({each.player for each in found.subjects} | {CONTROL})[:2]
    diplomacy = players[PlayerId(one)].diplomacy
    assert diplomacy is not None
    assert diplomacy[two - 1] == 0


def test_the_games_own_growth_by_age_acts_on_the_rounded_number() -> None:
    """A Stone Wall of 1080 grows to 1800. With 1.33 it read 1436 and then 2393 in match 7, and not 2394."""
    catalogue = load()
    found = planned(catalogue, PALISADES)

    def game(line: Line, stage: int) -> float:
        grown = stage >= 3
        if line.player == CONTROL or stage == 0:
            return 1800.0 if grown else 1080.0
        return 2393.0 if grown else 1436.0

    (said,) = judge(catalogue, found, read(content(found, game), found.mark))

    assert said.what == PROVEN


def test_what_is_added_stays_added_when_the_game_makes_a_number_grow() -> None:
    catalogue = load()
    found = planned(catalogue, "mapuche/tough_foot:improved")  # 15 more hit points.

    def game(line: Line, stage: int) -> float:
        own = 75.0 if stage >= 3 else 50.0
        return own if line.player == CONTROL or stage == 0 else own + 15

    (said,) = judge(catalogue, found, read(content(found, game), found.mark))

    assert said.what == PROVEN


def test_hurt_units_stay_in_the_square_of_their_player(tmp_path: Path) -> None:
    """A control hurts one unit for every number of every subject. In a neighbour's square they stand on buildings."""
    catalogue = load()
    both = [choose(catalogue, key, "perfect") for key in ("georgians/mounted_regen", "bengalis/ship_regen")]
    (match,) = matches([each for each in both if isinstance(each, Chosen)])
    found = plan(catalogue, match, "canticle-bench-1", 123456)
    path = tmp_path / "match.aoe2scenario"

    scenario.write(catalogue, found, path)

    text = "\n".join(str(getattr(e, "message", "")) for t in opened(path).trigger_manager.triggers for e in t.effects)
    spots = cast(
        "list[tuple[str, str, str]]",
        re.findall(r"crucibleHurt\d+ = xsCreateUnit\(\d+, (\d+), xsVectorSet\((\d+)\.5, (\d+)\.5", text),
    )
    assert len(spots) > 120
    for player, x, y in ((int(p), int(x), int(y)) for p, x, y in spots):
        row, column = divmod(player - 1, 3)
        assert 4 + column * 64 <= x < 4 + (column + 1) * 64
        assert 4 + row * 64 <= y < 4 + (row + 1) * 64
