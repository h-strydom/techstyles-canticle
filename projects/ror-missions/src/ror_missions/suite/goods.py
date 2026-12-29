"""Tests about goods: trade, the War Chest, ships, and sources that last longer."""

from collections.abc import Callable
from dataclasses import dataclass

from ror_missions.gives_up import announce, quits_after, told_as
from ror_missions.our_scripts import script
from ror_missions.settings import rome_id
from ror_missions.sources import last_longer
from ror_missions.suite.cell import Area, Cell, Window
from ror_missions.suite.entry import FOE, FRIEND, PERSON, Entry, Part, ours
from ror_missions.suite.seen import captured, defeated, destroyed, has, there
from scenarios.library import Trigger
from scenarios.rome import Seat

MARKET, DOCK, TRADE_CART, TRADE_BOAT, WAR_GALLEY = 84, 45, 128, 17, 21
WAR_CHEST, AXEMAN, CLUBMAN, FLAG = 44, 531, 281, 600
TOWN_CENTER, STORAGE_PIT, VILLAGER = 109, 562, 83
GRANARY, OAK, GOLD_MINE, BERRY_BUSH = 68, 411, 66, 59
WATER, BEACH = 1, 2
FOOD, WOOD, GOLD = 0, 1, 3  # What a player has.
SET, ADD, MULTIPLY = 1, 2, 4
LARGER_OR_EQUAL = 4
FRUIT = 3  # The state of a bush with berries. The game calls it dead, and counts it in no other state.
CLEARLY_MORE = 3  # Trees or bushes. A tree holds 80 wood, and a bush 150 food.
HOUSE, TOWER = 70, 79
GONE = 120  # Seconds after which he resigns.
WORKERS = 8  # Four took too little in the time to tell the two apart.
IN_THEIR_HANDS = 5  # Percent, about: up to 8 loads of 10 are not home yet, of some 1500 (guessed from one picture).

PAID_TO_FIRST, PAID_BY_FIRST = 451, 476  # What a player gave to player 1, and what he got from player 1.

PAYER = Part(Seat("Payer", "ASSYRIAN-CIV", gold=1000, script=script("payer")))
# A trader and one who gives up, once at war and once at peace. Each pair has a stance of its own.
AT_WAR = (ours("Trader at war"), ours("Quitter at war"))
AT_PEACE = (ours("Trader at peace"), ours("Quitter at peace"))
HOLDER = ours("Quitter with goods")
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


def trade_after_giving_up(trader_part: Part, quitter_part: Part) -> Callable[[Cell], None]:
    """See what is left of one who resigned, and whether another can still trade with it and shoot it down."""

    def build(cell: Cell) -> None:
        trader, quitter = cell.number(trader_part), cell.number(quitter_part)
        cell.runs(quitter_part, quits_after(GONE, quitter))  # With our message, which the person is to see.
        announce(cell.scenario, cell.number(PERSON), quitter, told_as(quitter_part.seat.name))
        cell.ground(WATER, cell.area(0, 0, 39, 7))
        (dock,) = cell.put(quitter_part, DOCK, (4, 6))
        _ = cell.put(trader_part, DOCK, (34, 6))
        boat = cell.put(trader_part, TRADE_BOAT, (30, 4))
        (market,) = cell.put(quitter_part, MARKET, (4, 12))
        _ = cell.put(trader_part, MARKET, (34, 12))
        cart = cell.put(trader_part, TRADE_CART, (30, 12))
        _ = cell.put(quitter_part, TOWER, (5, 30))
        _ = cell.put(quitter_part, VILLAGER, (16, 30))
        (house,) = cell.put(quitter_part, HOUSE, (28, 30))
        man = cell.put(trader_part, CLUBMAN, (16, 22))
        breakers = cell.put(trader_part, AXEMAN, (26, 24), (28, 24), (30, 24))
        cell.needs("he is out", Window(GONE, GONE + 40), defeated(quitter))
        spots = {DOCK: (4, 6), MARKET: (4, 12), TOWER: (5, 30), VILLAGER: (16, 30), HOUSE: (28, 30)}
        for kind, name in ((DOCK, "Dock"), (MARKET, "Market"), (TOWER, "Tower"), (VILLAGER, "Villager")):
            spot = cell.around(*spots[kind], 2)
            cell.note(f"the {name} is still his", Window(150, 160), there(quitter, kind, spot)(1))
            cell.note(f"the {name} belongs to nobody", Window(150, 160), there(0, kind, spot)(1))
        order = cell.at(160, "the cart trades")
        _ = order.new_effect.task_object(
            source_player=trader, selected_object_ids=cart, location_object_reference=market
        )
        cell.note("the cart brings gold from his Market", Window(160, 340), has(trader, GOLD, 1))
        empty = cell.at(345, "the cart goes, and the gold with it")
        _ = empty.new_effect.kill_object(source_player=trader, selected_object_ids=cart)
        _ = empty.new_effect.modify_resource(quantity=0, tribute_list=GOLD, source_player=trader, operation=SET)
        order = cell.at(350, "the boat trades")
        _ = order.new_effect.task_object(source_player=trader, selected_object_ids=boat, location_object_reference=dock)
        cell.must("something of his still stands", Window(150, 160), there(quitter, DOCK, cell.whole)(1))
        cell.note("the boat brings gold from his Dock", Window(350, 560), has(trader, GOLD, 1))
        cell.send(160, trader_part, man, (7, 30), fight=False)
        cell.note("his Tower kills the man beside it", Window(200, 260), destroyed(man[0]))
        cell.send(160, trader_part, breakers, (27, 29))
        cell.note("soldiers can destroy his House", Window(160, 400), destroyed(house))

    return build


def take_after_giving_up(cell: Cell) -> None:
    """See whether you can still take what one held who resigned, as a goal of a mission asks."""
    person, quitter = cell.number(PERSON), cell.number(HOLDER)
    cell.runs(HOLDER, quits_after(GONE, quitter))
    announce(cell.scenario, person, quitter, told_as(HOLDER.seat.name))
    cell.needs("he is out", Window(GONE, GONE + 40), defeated(quitter))
    kinds = {"War Chest": WAR_CHEST, "Artifact": rome_id("Artifact"), "Ruins": rome_id("Ruins")}
    for place, (name, kind) in enumerate(kinds.items()):
        spot = (6 + 8 * place, 4)
        (thing,) = cell.put(HOLDER, kind, spot)
        man = cell.put(PERSON, CLUBMAN, (spot[0], 16))
        cell.send(GONE + 40, PERSON, man, (spot[0], 6), fight=False)
        yours = captured(thing, person)
        cell.note(f"his {name} becomes yours", Window(GONE + 40, GONE + 160), yours)
    cell.must("your men are there", Window(GONE + 40, GONE + 160), there(person, CLUBMAN, cell.area(0, 0, 27, 10))(1))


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


@dataclass(frozen=True)
class _Source:
    """What the villagers of a town take, from what, and where they bring it."""

    stock: int
    thing: int
    amount: int
    brought_to: int
    word: str
    runs: str  # The script that sends everybody to this work.
    variables: int  # The first of five in the scenario. Tests on the same map must not share them.
    state: int | None = None  # In which state one is still there. A tree must be untouched, and has none.

    @property
    def parts(self) -> tuple[Part, Part]:
        """Return the plain player, and the one whose sources last."""
        return ours(f"Plain {self.word}", self.runs), ours(f"Lasting {self.word}", self.runs)


TREES = _Source(WOOD, OAK, 60, STORAGE_PIT, "wood", "cutters", 0)
MINES = _Source(GOLD, GOLD_MINE, 12, STORAGE_PIT, "gold", "miners", 5)
BUSHES = _Source(FOOD, BERRY_BUSH, 24, GRANARY, "food", "foragers", 10, FRUIT)


def _count(cell: Cell, source: _Source, area: Area, variable: int) -> None:
    """Add 1 for each number that is still reached. No single condition or effect tells how many there are."""
    for number in range(1, source.amount + 1):
        reached = cell.at(END_OF_WORK, f"{number} are left")
        _ = reached.new_condition.objects_in_area(
            quantity=number, object_list=source.thing, source_player=0, object_state=source.state, **area.fields()
        )
        _ = reached.new_effect.change_variable(quantity=1, operation=ADD, variable=variable)


def _that_last(source: _Source) -> Callable[[Cell], None]:
    """Compare two players with the same town and the same sources. One gets 150% out of each, at 60% of the speed.

    So his income should be 90%. It is 100% when nothing works, 150% when only the first half does, and 60% when only
    the second does. And clearly more should be left. A mine is too large to be used up in this time, so nothing is
    counted there. The effect that counts into a variable sees nothing of what belongs to nobody. So conditions do it,
    one for each number.
    """

    def build(cell: Cell) -> None:
        plain, lasting = (cell.number(part) for part in source.parts)
        for part, left in zip(source.parts, (0, 26), strict=True):
            _ = cell.put(part, TOWN_CENTER, (left + 8, 5))
            _ = cell.put(part, source.brought_to, (left + 8, 12))
            _ = cell.put(part, VILLAGER, *((left + 5 + each, 14) for each in range(WORKERS)))
            _ = cell.put(None, source.thing, *((left + 3 + n % 12, 16 + n // 12) for n in range(source.amount)))
        last_longer(cell.scenario, lasting, "Lasting")
        # The way home takes as long as before, so the income is above 90%. With nothing to count, the limit is strict.
        # Where trees and bushes are counted, he may have as much as the plain one, and what is still in their hands.
        most = 97 if source is MINES else 100 + IN_THEIR_HANDS
        lowest, highest, got, sources, more_sources = (source.variables + each for each in range(5))
        result = cell.at(END_OF_WORK, "compare")
        for player, variable, factor in ((plain, lowest, 80), (plain, highest, most), (lasting, got, 100)):
            _ = result.new_effect.modify_variable_by_resource(
                tribute_list=source.stock, source_player=player, operation=SET, variable=variable
            )
            _ = result.new_effect.change_variable(quantity=factor, operation=MULTIPLY, variable=variable)

        def compared(says: str, one: int, how: int, other: int) -> None:
            def look(trigger: Trigger) -> None:
                trigger.new_condition.compare_variables(variable=one, comparison=how, variable2=other)

            cell.must(says, Window(END_OF_WORK + 2, END_OF_WORK + 6), look)

        cell.needs(f"the plain one gets 100 {source.word}", Window(5, END_OF_WORK), has(plain, source.stock, 100))
        compared("he gets at least 80% of the plain income", got, LARGER_OR_EQUAL, lowest)
        compared(f"he gets at most {most}% of it", highest, LARGER_OR_EQUAL, got)
        if source is not MINES:
            _ = result.new_effect.change_variable(quantity=CLEARLY_MORE, operation=ADD, variable=sources)
            _count(cell, source, cell.area(0, 14, 17, 23), sources)
            _count(cell, source, cell.area(26, 14, 43, 23), more_sources)
            compared("he has at least 3 more sources left", more_sources, LARGER_OR_EQUAL, sources)
        for player, name in ((plain, "plain"), (lasting, "lasting")):
            for amount in (200, 400, 600, 800):
                cell.note(
                    f"{name} got {amount} {source.word}", Window(5, END_OF_WORK), has(player, source.stock, amount)
                )

    return build


GOODS = (
    Entry(
        "trade by land",
        "A Trade Cart brings gold from the Market of an ally",
        (38, 12),
        (PERSON, FRIEND),
        trade_by_land,
    ),
    *(
        Entry(
            f"trade with one who gave up, {name}",
            "What a player who resigned leaves behind can still be seen",
            (40, 34),
            pair,
            trade_after_giving_up(*pair),
            enemies=(pair,) if name == "at war" else (),
        )
        for name, pair in (("at war", AT_WAR), ("at peace", AT_PEACE))
    ),
    Entry(
        "take from one who gave up",
        "A War Chest, an Artifact and Ruins of a player who resigned can still be seen",
        (28, 20),
        (PERSON, HOLDER),
        take_after_giving_up,
        enemies=((PERSON, HOLDER),),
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
    *(
        Entry(
            f"{source.word} that lasts",
            f"A trigger can make sources of {source.word} last longer at a slightly lower income",
            (46, 26),
            source.parts,
            _that_last(source),
        )
        for source in (TREES, MINES, BUSHES)
    ),
)
