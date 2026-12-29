"""Every opponent's script runs for 40 minutes in a model of the game (script_model/README.md, #4318)."""

import os
from concurrent.futures import ProcessPoolExecutor

import pytest
from script_model.dying import still_says_left
from script_model.opponents import names
from script_model.places import bad_places
from script_model.run import Found, look
from script_model.unjudged import CANNOT, LEFT_OUT, OPEN

PROCESSES = int(os.environ.get("SCRIPT_MODEL_PROCESSES", "4"))
CHECKS = (
    "attack first",
    "attack goes on",
    "attack size",
    "landing first",
    "landing goes on",
    "landing size",
    "raids first",
    "raids goes on",
    "raids size",
    "calm",
    "guards",
    "called",
    "hero",
    "orders",
    "mark",
    "to and fro",
    "from nobody",
)


@pytest.fixture(scope="module")
def seen() -> tuple[list[Found], set[str]]:
    with ProcessPoolExecutor(PROCESSES) as pool:
        looks = list(pool.map(look, names()))
    words = {word for _, left_out in looks for word in left_out}
    return [each for found, _ in looks for each in found], words


@pytest.mark.parametrize("check", CHECKS)
def test_no_opponent_fails_the_check(seen: tuple[list[Found], set[str]], check: str) -> None:
    faults: dict[str, list[Found]] = {}
    for each in seen[0]:
        if each.check == check and (each.name, check) not in CANNOT | OPEN:
            faults.setdefault(each.name, []).append(each)
    lines = [f"{name}: {all_[0].seen} ({'; '.join(each.where for each in all_)})" for name, all_ in faults.items()]
    assert not lines, "\n".join(lines)


def test_new_soldiers_gather_on_open_ground() -> None:
    bad = bad_places()
    assert not bad, "\n".join(bad)


def test_every_found_check_has_a_test(seen: tuple[list[Found], set[str]]) -> None:
    assert {each.check for each in seen[0]} <= set(CHECKS)


def test_the_model_knows_every_word_that_matters(seen: tuple[list[Found], set[str]]) -> None:
    assert seen[1] <= LEFT_OUT


def test_no_open_fault_is_left_out_that_is_gone(seen: tuple[list[Found], set[str]]) -> None:
    """The list of open faults empties: an entry goes with the repair of its fault."""
    assert not set(OPEN) - {(each.name, each.check) for each in seen[0]}


def test_a_wave_that_dies_as_it_is_picked_does_not_stop_the_next() -> None:
    with ProcessPoolExecutor(PROCESSES) as pool:
        stopped = [name for name in pool.map(still_says_left, names()) if name]
    assert not stopped
