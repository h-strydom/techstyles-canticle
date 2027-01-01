"""A Monk with a Relic, beside the player's first finished Monastery: the buff of an achievement.

A trigger sees that a Monastery stands, the script creates the Monk on a tile that shares a side with it, so no wall
is between them, and only then a line says so. No trigger puts anything into a building: that closed the game
(F-0060). Where all twelve tiles are taken, the script tries again each second.
"""

from AoE2ScenarioParser.datasets.buildings import BuildingInfo  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.trigger_lists import (  # pyright: ignore[reportMissingTypeStubs] it has none
    Comparison,
    ObjectState,
    Operation,
    PanelLocation,
)
from AoE2ScenarioParser.datasets.units import UnitInfo  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible import variables
from crucible.battle import Battle
from crucible.field import YOU
from scenarios.library import Scenario, new_trigger

EFFECT = "relic_monk"
LINE = "A Monk with a Relic waits at your Monastery"
_SHOWN_FOR = 10  # seconds
_WAITS, _CAME = 1, 2  # what the trigger variable holds

# The middle of a Monastery of 3 by 3 tiles is the middle of a tile, so two away is the middle of the tile beside it.
SCRIPT = f"""int crucibleMonkList = -1;
const float cMonkMap = 0.0;  // the size of the map in tiles. The writer of the scenario fills it in.

void crucibleMonkAt(float x = 0.0, float y = 0.0) {{
    bool inside = (x > 0.0) && (y > 0.0) && (x < cMonkMap) && (y < cMonkMap);
    if (inside && (xsTriggerVariable({variables.RELIC}) == {_WAITS})) {{
        if (xsCreateUnit({UnitInfo.MONK_WITH_RELIC.ID}, {YOU}, xsVectorSet(x, y, 0.0), false, false, true) >= 0) {{
            xsSetTriggerVariable({variables.RELIC}, {_CAME});
        }}
    }}
}}

void crucibleMonkLook() {{
    if (xsTriggerVariable({variables.RELIC}) == {_WAITS}) {{
        crucibleMonkList = xsGetPlayerUnitIds({YOU}, {BuildingInfo.MONASTERY.ID}, crucibleMonkList);
        int best = -1;
        float most = 0.0;
        for (i = 0; < xsArrayGetSize(crucibleMonkList)) {{
            int unit = xsArrayGetInt(crucibleMonkList, i);
            if (xsGetUnitHitpoints(unit) > most) {{
                most = xsGetUnitHitpoints(unit);
                best = unit;
            }}
        }}
        if (best >= 0) {{
            float x = xsVectorGetX(xsGetUnitPosition(best));
            float y = xsVectorGetY(xsGetUnitPosition(best));
            for (i = -1; <= 1) {{
                crucibleMonkAt(x + i, y - 2.0);
                crucibleMonkAt(x + i, y + 2.0);
                crucibleMonkAt(x - 2.0, y + i);
                crucibleMonkAt(x + 2.0, y + i);
            }}
        }}
    }}
}}

rule crucibleMonk
    active
    minInterval 1
    maxInterval 1
{{
    crucibleMonkLook();
}}
"""


def add(scenario: Scenario, battle: Battle) -> None:
    """Add the Monk to a battle that gives him."""
    if all(each.do != EFFECT for each in battle.players[0].effects):
        return
    size = f"const float cMonkMap = {scenario.map_manager.map_size}.0;"
    scenario.xs_manager.add_script(xs_string=SCRIPT.replace("const float cMonkMap = 0.0;", size))
    stands = new_trigger(scenario, "Crucible: your first Monastery stands")
    _ = stands.new_condition.objects_in_area(
        quantity=1,
        object_list=BuildingInfo.MONASTERY.ID,
        source_player=YOU,
        area_x1=0,
        area_y1=0,
        area_x2=scenario.map_manager.map_size - 1,
        area_y2=scenario.map_manager.map_size - 1,
        object_state=ObjectState.ALIVE,
    )
    _ = stands.new_effect.change_variable(quantity=_WAITS, operation=Operation.SET, variable=variables.RELIC)
    came = new_trigger(scenario, "Crucible: the Monk with a Relic has come")
    _ = came.new_condition.variable_value(quantity=_CAME, variable=variables.RELIC, comparison=Comparison.EQUAL)
    _ = came.new_effect.display_instructions(
        source_player=YOU,
        message=LINE,
        display_time=_SHOWN_FOR,
        instruction_panel_position=PanelLocation.BOTTOM,  # the one nearest the centre of the screen
    )
