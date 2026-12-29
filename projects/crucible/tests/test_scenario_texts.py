"""No line that a battle puts on the screen of the game is empty."""

from pathlib import Path

import pytest

from crucible.battle import Battle, Player
from crucible.scenario_file import write
from scenarios.library import opened

SEND_CHAT, DISPLAY_INSTRUCTIONS = 3, 20
EIGHT = tuple(
    Player(civ, team)
    for team, civ in enumerate(("Britons", "Franks", "Goths", "Teutons", "Turks", "Vikings", "Persians", "Huns"), 1)
)


@pytest.mark.parametrize("goal", ["conquer", "king", "raze"])
def test_no_text_of_ours_is_empty(tmp_path: Path, goal: str) -> None:
    path = tmp_path / "battle.aoe2scenario"
    write(Battle(seed=1, mark=1, players=EIGHT, goal=goal), path)
    scenario = opened(path)
    assert scenario.message_manager.instructions.strip("\0 \n")
    for trigger in scenario.trigger_manager.triggers:
        if trigger.display_on_screen or trigger.display_as_objective:
            assert trigger.description.strip("\0 \n"), trigger.name
            assert trigger.short_description.strip("\0 \n"), trigger.name
        for effect in trigger.effects:
            if effect.effect_type in (SEND_CHAT, DISPLAY_INSTRUCTIONS):
                assert str(effect.message).strip("\0 \n"), trigger.name
    assert 'xsChatData("")' not in "".join(
        str(e.message) for t in scenario.trigger_manager.triggers for e in t.effects if e.message
    )
