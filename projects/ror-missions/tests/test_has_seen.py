"""Whoever attacks nobody before he has seen a target remembers that he did (#4319: the Raid sent no wave at all)."""

import pytest
from script_model.model import Model
from script_model.opponents import LEVELS, opponent
from script_model.play import END, TOLD, send
from script_model.state import PASS, Assumptions
from script_model.unjudged import CANNOT
from wave_passes import Passes

from ror_missions.settings import all_settings

WAITING = [
    f"{mission}.{number}"
    for mission, players in all_settings().items()
    for number, his in players.items()
    if his.get("attack", {}).get("waits")
]
# The camp of the person is all that the model can show, and it lies where this one looks for nobody.
SEEING = [name for name in WAITING if (name, "attack first") not in CANNOT]


def _first_wave(name: str, sight: tuple[int, int]) -> int | None:
    """Give the second of his first wave, when the person can be seen in these seconds only."""
    him = opponent(name)
    model = Model(him, LEVELS["moderate"], Assumptions())
    state = model.state
    state.sight = sight
    while state.time < END:
        model.run(state.time + PASS)
        if state.time == TOLD:
            send(him, model)
        if waves := [second for second, group, men in state.log if group == state.names["wave"] and men]:
            return waves[0]
    return None


@pytest.mark.parametrize("name", SEEING)
def test_who_has_seen_a_target_once_attacks_at_his_minute(name: str) -> None:
    assert _first_wave(name, (240, 300)) is not None


@pytest.mark.parametrize("name", WAITING)
def test_who_has_seen_nothing_attacks_nobody(name: str) -> None:
    assert _first_wave(name, (1, 0)) is None


def test_a_new_wave_forgets_that_the_last_one_found_nobody() -> None:
    play = Passes("ave-caesar-2", 3, "gl-gave-up", gl_order=1, gl_found_others=0, gl_distance=0)
    play.run(picks=True)
    play.run()
    assert play.goals["gl-gave-up"] == 1  # The first wave has looked where he saw somebody.
    play.goals["gl-distance"] = 30  # The next one is still on its way there.
    play.run(picks=True)
    assert play.goals["gl-gave-up"] == 0
