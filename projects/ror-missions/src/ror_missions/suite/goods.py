"""Tests about goods: trade, the War Chest, ships, and sources that last longer."""

from ror_missions.our_scripts import script
from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import FOE, FRIEND, PERSON, Entry, Part, ours
from ror_missions.suite.seen import has, there
from scenarios.library import Trigger
from scenarios.rome import Seat

MARKET, DOCK, TRADE_CART, TRADE_BOAT, WAR_GALLEY = 84, 45, 128, 17, 21
WAR_CHEST, AXEMAN, CLUBMAN, FLAG = 44, 531, 281, 600
TOWN_CENTER, STORAGE_PIT, VILLAGER, OAK = 109, 562, 83, 411
WATER, BEACH = 1, 2
WOOD, GOLD = 1, 3  # What a player has.
WOOD_PRODUCTIVITY = 189  # What a player gets for each wood that he takes out of a tree, as a factor.
WORK_RATE = 13  # An attribute of a unit.
CUTTERS = (123, 218)  # A villager has another id while he cuts wood.
SET, MULTIPLY, DIVIDE = 1, 4, 5
LARGER, LARGER_OR_EQUAL = 2, 4

PAID_TO_FIRST, PAID_BY_FIRST = 451, 476  # What a player gave to player 1, and what he got from player 1.

PAYER = Part(Seat("Payer", "ASSYRIAN-CIV", gold=1000, script=script("payer")))
PLAIN, LASTING = ours("Plain", "cutters"), ours("Lasting", "cutters")
WOODS = 60
END_OF_WORK = 600


def trade_by_land(cell: Cell) -> None:
    _ = cell.put(FRIEND, MARKET, (4, 5))
    (market,) = cell.put(PERSON, MARKET, (32, 5))
    cart = cell.put(FRIEND, TRADE_CART, (7, 5))
    order = cell.at(10, "trade")
    _ = order.new_effect.task_object(
        source_player=cell.number(FRIEND), selected_object_ids=cart, location_object_reference=market
    )
    cell.must("trade brings gold", Window(10, 300), has(cell.number(FRIEND), GOLD, 1))


def trade_by_sea(cell: Cell) -> None:
    """The foe trades with the friend, who is neutral to him, so that nobody else brings him gold."""
    cell.ground(WATER, cell.area(3, 3, 36, 8))
    _ = cell.put(FOE, DOCK, (5, 5))
    (dock,) = cell.put(FRIEND, DOCK, (34, 5))
    boat = cell.put(FOE, TRADE_BOAT, (9, 6))
    order = cell.at(10, "trade")
    _ = order.new_effect.task_object(
        source_player=cell.number(FOE), selected_object_ids=boat, location_object_reference=dock
    )
    cell.must("trade brings gold", Window(10, 300), has(cell.number(FOE), GOLD, 1))


def ship_over_a_beach(cell: Cell) -> None:
    cell.ground(WATER, cell.area(2, 2, 11, 9))
    cell.ground(BEACH, cell.area(12, 2, 13, 9))
    cell.ground(WATER, cell.area(14, 2, 23, 9))
    ship = cell.put(FOE, WAR_GALLEY, (6, 5))
    cell.send(10, FOE, ship, (19, 5), fight=False)
    beyond = there(cell.number(FOE), WAR_GALLEY, cell.area(15, 2, 23, 9))
    cell.must("the ship is on the other side", Window(10, 90), beyond(1))


def war_chest(cell: Cell) -> None:
    """Take a chest of the foe, bring it between the flags, and let him come for it."""
    person, foe = cell.number(PERSON), cell.number(FOE)
    (chest,) = cell.put(FOE, WAR_CHEST, (14, 6))
    first, second = cell.put(PERSON, CLUBMAN, (3, 6)), cell.put(FOE, AXEMAN, (34, 6))
    _ = cell.put(None, FLAG, (4, 14), (8, 14), (4, 18), (8, 18))
    goal = cell.area(4, 14, 8, 18)
    cell.send(10, PERSON, first, (13, 6), fight=False)
    cell.must("the person gets the chest", Window(10, 60), there(person, WAR_CHEST, cell.whole)(1))
    cell.send(70, PERSON, [chest], (6, 16), fight=False)
    cell.send(70, PERSON, first, (24, 3), fight=False)
    cell.must("the chest walks to the goal", Window(70, 130), there(person, WAR_CHEST, goal)(1))
    cell.send(140, FOE, second, (7, 16), fight=False)
    cell.note("the foe takes the chest back", Window(140, 220), there(foe, WAR_CHEST, cell.whole)(1))
    cell.note("the chest stays the person's", Window(218, 222), there(person, WAR_CHEST, cell.whole)(1))


def tribute(cell: Cell) -> None:
    """Somebody pays 200 gold when he is asked, as in Coup. A computer player pays here, because nobody plays."""
    payer = cell.number(PAYER)
    _ = cell.put(PAYER, MARKET, (5, 5))
    cell.needs("he has his gold at first", Window(5, 25), has(payer, GOLD, 1000))
    cell.must("a trigger sees that he paid 200", Window(30, 60), has(payer, PAID_TO_FIRST, 200))
    cell.note("the person also counts it", Window(30, 60), has(cell.number(PERSON), PAID_BY_FIRST + payer - 1, 200))
    for left in (801, 751):
        cell.note(f"{left} gold or more is left", Window(58, 60), has(payer, GOLD, left))


def _last_longer(cell: Cell, player: int) -> None:
    """Give a player 150% out of each tree, at 60% of the speed."""
    change = cell.at(1, "sources last longer")
    for quantity, operation in ((3, MULTIPLY), (2, DIVIDE)):
        _ = change.new_effect.modify_resource(
            quantity=quantity, tribute_list=WOOD_PRODUCTIVITY, source_player=player, operation=operation
        )
    for kind in CUTTERS:
        for quantity, operation in ((3, MULTIPLY), (5, DIVIDE)):
            _ = change.new_effect.modify_attribute(
                quantity=quantity,
                object_list_unit_id=kind,
                source_player=player,
                operation=operation,
                object_attributes=WORK_RATE,
            )


def sources_that_last(cell: Cell) -> None:
    """Two players with the same town and the same wood. One gets 150% out of each tree, at 60% of the speed.

    So his income should be 90%, and more trees should be left.
    """
    plain, lasting = cell.number(PLAIN), cell.number(LASTING)
    for part, left in ((PLAIN, 0), (LASTING, 26)):
        _ = cell.put(part, TOWN_CENTER, (left + 8, 5))
        _ = cell.put(part, STORAGE_PIT, (left + 8, 12))
        _ = cell.put(part, VILLAGER, *((left + 6 + each, 14) for each in range(4)))
        _ = cell.put(None, OAK, *((left + 3 + each % 12, 16 + each // 12) for each in range(WOODS)))
    _last_longer(cell, lasting)
    income, less, trees, more_trees = 0, 1, 2, 3  # Variables of the scenario.
    result = cell.at(END_OF_WORK, "compare")
    for player, variable, factor in ((plain, income, 8), (lasting, less, 10)):
        _ = result.new_effect.modify_variable_by_resource(
            tribute_list=WOOD, source_player=player, operation=SET, variable=variable
        )
        _ = result.new_effect.change_variable(quantity=factor, operation=MULTIPLY, variable=variable)
    for left, variable in ((0, trees), (26, more_trees)):
        result.new_effect.count_units_into_variable(
            object_list_unit_id=OAK, source_player=0, variable2=variable, **cell.area(left, 14, left + 17, 23).fields()
        )

    def compared(one: int, how: int, other: int) -> None:
        def look(trigger: Trigger) -> None:
            trigger.new_condition.compare_variables(variable=one, comparison=how, variable2=other)

        words = {less: "he gets at least 80% of the plain income", more_trees: "he has more trees left"}
        cell.must(words[one], Window(END_OF_WORK + 2, END_OF_WORK + 6), look)

    cell.needs("the plain one gets 100 wood", Window(5, END_OF_WORK), has(plain, WOOD, 100))
    compared(less, LARGER_OR_EQUAL, income)
    compared(more_trees, LARGER, trees)
    for player, name in ((plain, "plain"), (lasting, "lasting")):
        for amount in (200, 400, 600, 800):
            cell.note(f"{name} got {amount} wood", Window(5, END_OF_WORK), has(player, WOOD, amount))


GOODS = (
    Entry(
        "trade by land",
        "A Trade Cart brings gold from the Market of an ally",
        (38, 12),
        (PERSON, FRIEND),
        trade_by_land,
    ),
    Entry(
        "trade by sea",
        "A Trade Boat brings gold from the Dock of a neutral player",
        (40, 12),
        (FOE, FRIEND),
        trade_by_sea,
    ),
    Entry("ship over a beach", "A ship sails over a beach", (26, 12), (FOE,), ship_over_a_beach),
    Entry("War Chest", "A War Chest changes sides, walks and is seen at the goal", (40, 22), (PERSON, FOE), war_chest),
    Entry("tribute", "A trigger sees that somebody paid what he was asked for", (12, 12), (PERSON, PAYER), tribute),
    Entry(
        "sources that last",
        "A trigger can make sources last longer at a slightly lower income",
        (46, 26),
        (PLAIN, LASTING),
        sources_that_last,
    ),
)
