"""Changes how work goes, by triggers alone: sources that last longer, a fast Wonder, and boats that find fish.

For the sources of an opponent see rules/README.md, "Sources that last longer". The work of each villager names a factor
of his player. It says how much the player gets for what leaves the source. We make it 150%, and the villagers 60% as
fast, so the income is 90%. The numbers of both are read from the game's data.
"""

from ror_missions.changes import seconds_for_wonder
from ror_missions.conversion import switched
from ror_missions.names import object_name
from ror_missions.originals import Original
from scenarios.library import Scenario, Trigger, new_trigger

FACTORS = (47, 79, 189, 190, 216, 219)  # Gold, stone, wood, food from bushes, farms and hunting, herds, and fish.
# A villager has another id for each kind of work. The last four are fishing boats.
GATHERERS = {
    **{"fisher": (56, 57), "forager": (120, 354), "hunter": (122, 216), "woodcutter": (123, 218)},
    **{"stone miner": (124, 220), "farmer": (214, 259), "gold miner": (579, 581, 2333, 2334)},
    **{"shepherd": (590, 592, 1891, 1892), "boat": (13, 15, 2171, 2174)},
}
WORK_RATE = 13
FISH = frozenset({"Salmon", "Tuna", "Shore Fish", "Whale"})
SEARCH_RADIUS, FAR = 23, 30  # Tiles. A boat of AoE2 looks so far for its next fish, and one of Rome only 8.
TRAIN_TIME = 101  # Of a building: the seconds that one villager takes for it.
SET, MULTIPLY, DIVIDE = 1, 4, 5
type _Steps = tuple[tuple[int, int], ...]  # Triggers count in whole numbers.
MORE, SLOWER = ((3, MULTIPLY), (2, DIVIDE)), ((3, MULTIPLY), (5, DIVIDE))
MORE_ON_HARD, SLOWER_ON_HARD = ((3, MULTIPLY), (2, DIVIDE)), ((2, MULTIPLY), (3, DIVIDE))  # On top of those.
# A trigger's condition Difficulty Level counts backwards: 4 is Easiest, then Standard, Moderate, Hard, Hardest and -1
# for Extreme. Each entry is what one trigger asks, as (number, inverted), so that on each difficulty exactly one entry
# of all holds. Hard and above are "none of the three below", so no number for Extreme is needed.
ON_LEVEL: dict[str, tuple[tuple[tuple[int, int], ...], ...]] = {
    "standard": (((4, 0),), ((3, 0),)),
    "moderate": (((2, 0),),),
    "hard": (((4, 1), (3, 1), (2, 1)),),
}


def last_longer(scenario: Scenario, player: int, name: str) -> None:
    """Give a player 150% out of each source, at 60% of the speed, from the second second on.

    On Hard it is 225% at 40%, so a source lasts half as long again at the same income.
    """
    always = new_trigger(scenario, f"{name}: sources last longer")
    _ = always.new_condition.timer(timer=1)
    _change(always, player, MORE, SLOWER)
    hard = new_trigger(scenario, f"{name}: sources last even longer on Hard")
    _ = hard.new_condition.timer(timer=1)
    (asked,) = ON_LEVEL["hard"]
    ask_level(hard, asked)
    _change(hard, player, MORE_ON_HARD, SLOWER_ON_HARD)


def ask_level(trigger: Trigger, asked: tuple[tuple[int, int], ...]) -> None:
    """Let a trigger run only on the difficulties of one entry of ON_LEVEL."""
    for quantity, inverted in asked:
        _ = trigger.new_condition.difficulty_level(quantity=quantity, inverted=inverted)


def _change(change: Trigger, player: int, more: _Steps, slower: _Steps) -> None:
    for factor in FACTORS:
        for quantity, operation in more:
            _ = change.new_effect.modify_resource(
                quantity=quantity, tribute_list=factor, source_player=player, operation=operation
            )
    for kind in (each for kinds in GATHERERS.values() for each in kinds):
        for quantity, operation in slower:
            _ = change.new_effect.modify_attribute(
                quantity=quantity,
                object_list_unit_id=kind,
                source_player=player,
                operation=operation,
                object_attributes=WORK_RATE,
            )


def fast_wonder(scenario: Scenario, mission: str) -> None:
    """Let the Wonder of the person go up faster, in a mission that is about it."""
    if not (seconds := seconds_for_wonder(mission)):
        return
    change = new_trigger(scenario, "The Wonder goes up fast")
    _ = change.new_condition.timer(timer=1)
    wonder_takes(change, 1, seconds)


def wonder_takes(trigger: Trigger, player: int, seconds: int) -> None:
    """Set how long one villager of a player builds a Wonder."""
    (wonder,) = switched(("Wonder",), "buildings")
    _ = trigger.new_effect.modify_attribute(
        quantity=seconds, object_list_unit_id=wonder, source_player=player, operation=SET, object_attributes=TRAIN_TIME
    )


def find_fish(scenario: Scenario, original: Original) -> None:
    """Let the fishing boats of everybody go on to the next fish, also when it is of another kind.

    The data lets a boat take every kind that gives food. It stops because it looks only 8 tiles around itself.
    """
    if not any(object_name(thing.kind) in FISH for thing in original.neutral):
        return
    change = new_trigger(scenario, "Fishing boats look farther for the next fish")
    _ = change.new_condition.timer(timer=1)
    for player in original.players:
        for boat in GATHERERS["boat"]:
            _ = change.new_effect.modify_attribute(
                quantity=FAR,
                object_list_unit_id=boat,
                source_player=player.number,
                operation=SET,
                object_attributes=SEARCH_RADIUS,
            )
