"""Tests of what the campaigns ask of opponents and triggers, and what only the game can show."""

from dataclasses import replace

from ror_missions.changes import seconds_for_wonder
from ror_missions.landing import Landing, by_sea
from ror_missions.opponents import Shipping, general
from ror_missions.reinforcements import March, send_soldiers
from ror_missions.settings import Attack, Settings, Transport
from ror_missions.signals import WONDER_FALLEN, signal
from ror_missions.sources import wonder_takes
from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import FRIEND, PERSON, Entry, Part, ours
from ror_missions.suite.players import FINISHED
from ror_missions.suite.sea import ASHORE, SHIP, SIZE, SOLDIERS, strait
from ror_missions.suite.seen import any_of, destroyed, has, hurt, owns, there
from ror_missions.waves import Leader
from scenarios.library import new_trigger

CLUBMAN, LIGHT_TRANSPORT, SCOUT_SHIP, BARRACKS, HOUSE = 281, 545, 539, 12, 70
ROAMER, AVENGER, SEEKER, RIVAL = ours("Roamer"), ours("Avenger"), ours("Seeker"), ours("Rival")
ESCORT, SENDER, INVADER = ours("Escort"), ours("Sender"), ours("Invader")
# A town with ships, as the Libyans of Naval Warfare have.
ADMIRALTY = Part(replace(ours("Admiralty", food=2000, wood=2000).seat, gold=500, age=1))
TOWN_CENTER, VILLAGER, DOCK, GOLD_MINE, OAK, FISHING_BOAT, WATER = 109, 83, 45, 66, 348, 13, 1
# A town that can pay for a Wonder at once.
HASTY = Part(replace(ours("Hasty", food=1000, wood=1500).seat, gold=1500, stone=1500, age=3))
WONDER = 276
GOLD, GOLD_TRIBUTE, HIT = 3, 3, 74  # The stock of gold, and fewer hit points than a House has at the start.
# A player's stock with this number plus that of another holds what he has sent to him, as far as the data tell.
SENT_TO = 450


def _settings(pause: float, size: int, at: list[str], attack: Attack) -> Settings:
    """Give an attack with the same pace on every level."""
    pace = Attack(first=attack.get("first", 0.2), pause=pause, size=[size, size])
    return Settings(attack={**attack, **pace, "at": at}, levels={"standard": pace, "hard": pace})


def tour(cell: Cell) -> None:
    """Nobody is to be seen, so each wave takes the next place of the list."""
    _ = cell.put(ROAMER, CLUBMAN, *((4, y) for y in range(8, 14)))
    number = cell.number(ROAMER)
    places = [list(cell.tile(24, 4)), list(cell.tile(24, 17))]
    wishes = _settings(0.75, 2, ["villagers"], Attack(tour=places))
    cell.runs(ROAMER, general(wishes, Leader(number, cell.tile(24, 4))))
    cell.must("2 go to the first place", Window(15, 120), there(number, CLUBMAN, cell.around(24, 4, 4))(2))
    cell.must("2 go to the second place", Window(50, 240), there(number, CLUBMAN, cell.around(24, 17, 4))(2))


def provoked(cell: Cell) -> None:
    """By the clock nobody would leave for half an hour. One hit on one of them sends all of them."""
    theirs = cell.put(AVENGER, CLUBMAN, *((6, y) for y in range(7, 13)))
    (house,) = cell.put(PERSON, HOUSE, (38, 10))
    hitter = cell.put(PERSON, CLUBMAN, (16, 10))
    number = cell.number(AVENGER)
    wishes = _settings(30, 1, ["buildings"], Attack(first=30, provoked=True))
    wishes["levels"] = {level: Attack(first=30, size=[1, 1]) for level in ("standard", "moderate", "hard")}
    cell.runs(AVENGER, general(wishes, Leader(number, cell.tile(36, 10))))
    order = cell.at(30, "hit one of them")
    _ = order.new_effect.task_object(
        source_player=cell.number(PERSON), selected_object_ids=hitter, location_object_reference=theirs[2]
    )
    cell.spoils("they left before the hit", Window(5, 29), there(number, CLUBMAN, cell.area(24, 0, 41, 19))(1))
    cell.must("their House is hit", Window(30, 180), hurt(house, HIT))


def rival(cell: Cell) -> None:
    """He goes for his rival until he has seen a building of the person, which a trigger puts up later."""
    _ = cell.put(SEEKER, CLUBMAN, *((10, y) for y in range(8, 14)))
    (theirs,) = cell.put(RIVAL, HOUSE, (36, 10))
    number = cell.number(SEEKER)
    wishes = _settings(0.5, 2, ["buildings"], Attack(rival=cell.number(RIVAL)))
    cell.runs(SEEKER, general(wishes, Leader(number, cell.tile(36, 10), person=cell.tile(4, 3))))
    x, y = cell.tile(4, 3)
    appears = cell.at(90, "a House of yours appears")
    _ = appears.new_effect.create_object(
        object_list_unit_id=HOUSE, source_player=cell.number(PERSON), location_x=x, location_y=y
    )
    cell.must("the House of the rival is hit first", Window(10, 89), hurt(theirs, HIT))
    cell.must("then they come to your House", Window(100, 300), there(number, CLUBMAN, cell.around(4, 3, 3))(2))


def escort(cell: Cell) -> None:
    """The warships sail with the transport to the far shore."""
    _ = strait(cell)
    _ = cell.put(ESCORT, CLUBMAN, *SOLDIERS)
    _ = cell.put(ESCORT, BARRACKS, (4, 9))
    _ = cell.put(ESCORT, LIGHT_TRANSPORT, SHIP)
    _ = cell.put(ESCORT, SCOUT_SHIP, (14, 4), (14, 14))
    number = cell.number(ESCORT)
    plan = Landing(
        cell.tile(*ASHORE),
        goal=cell.tile(36, 9),
        first=10,
        pause=20,
        boards=60,
        near=14,
        inland=12,
        escort=True,
    )
    cell.runs(ESCORT, f"{general(Settings(), Leader(number))}\n{by_sea(plan)}")
    cell.must("4 Clubmen are on the far shore", Window(30, 400), there(number, CLUBMAN, cell.area(26, 0, 41, 19))(4))
    cell.must(
        "both warships are off that shore", Window(30, 400), there(number, SCOUT_SHIP, cell.area(19, 0, 27, 19))(2)
    )


def both_ways(cell: Cell) -> None:
    """Some of his soldiers sail, and those who stay at home still leave on foot afterwards."""
    _ = strait(cell)
    (near,) = cell.put(PERSON, HOUSE, (2, 2))
    _ = cell.put(INVADER, CLUBMAN, *SOLDIERS, (2, 16), (2, 17), (3, 16), (3, 17))
    _ = cell.put(INVADER, LIGHT_TRANSPORT, SHIP)
    number = cell.number(INVADER)
    plan = Landing(cell.tile(*ASHORE), goal=cell.tile(36, 9), first=0, pause=0, boards=60, near=9, inland=12)
    wishes = _settings(5, 4, ["buildings"], Attack(first=2))
    # As in a mission: with it the waves leave out whoever is ashore already.
    wishes["landing"] = Transport(first=0.2, pause=10, size=8)
    far_shore = (*cell.tile(38, 9), 10)  # What lies across the water, so that no wave on foot aims at it.
    leads = Leader(number, cell.tile(2, 4), beaches=(cell.tile(*ASHORE),), cut=(far_shore,))
    cell.runs(INVADER, general(wishes, leads, ships=Shipping(plan)))
    cell.must("4 Clubmen are on the far shore", Window(30, 300), there(number, CLUBMAN, cell.area(26, 0, 41, 19))(4))
    cell.must("then those at home hit your House on foot", Window(120, 400), hurt(near, HIT))


def tribute(cell: Cell) -> None:
    """The count that asks whether you have paid. A trigger sends the gold, so your own click stays to be seen."""
    person, friend = cell.number(PERSON), cell.number(FRIEND)
    send = cell.at(10, "send 200 gold")
    _ = send.new_effect.modify_resource(quantity=300, tribute_list=GOLD, source_player=person, operation=2)
    _ = send.new_effect.tribute(quantity=200, tribute_list=GOLD_TRIBUTE, source_player=person, target_player=friend)
    cell.spoils("the count stood there before", Window(2, 9), has(person, SENT_TO + friend, 1))
    cell.must("the friend has the gold", Window(12, 40), has(friend, GOLD, 150))
    cell.must("the count says 200 sent", Window(12, 40), has(person, SENT_TO + friend, 200))
    cell.note("the count says 250, with the fee", Window(12, 40), has(person, SENT_TO + friend, 250))


def reinforcements(cell: Cell) -> None:
    """New soldiers come from a camp and walk to the city, up to two, while the camp stands."""
    (camp,) = cell.put(SENDER, HOUSE, (5, 5))
    number = cell.number(SENDER)
    sent = new_trigger(cell.scenario, "reinforcements: the camp sends soldiers")
    send_soldiers(sent, number, CLUBMAN, camp, March(at=cell.tile(8, 8), to=cell.tile(30, 8), every=20, most=2))
    cell.must("one walks to the city", Window(20, 90), there(number, CLUBMAN, cell.around(30, 8, 4))(1))
    cell.must("a second one follows", Window(40, 140), there(number, CLUBMAN, cell.around(30, 8, 4))(2))
    cell.never("a third one comes", Window(60, 180), there(number, CLUBMAN, cell.whole)(3))


def naval_war(cell: Cell) -> None:
    """In Naval Warfare the enemy built many ships and never attacked.

    His two first ships lie far from the Dock that he builds, and the target is across the sea. Gold lies on an island,
    near enough that he wants a Storage Pit there and can never build it. That made his script call each wave home.
    """
    cell.ground(WATER, cell.area(20, 0, 59, 23))
    cell.ground(0, cell.area(23, 10, 26, 13))  # The island with the gold, which no villager reaches.
    _ = cell.put(ADMIRALTY, TOWN_CENTER, (12, 12))
    _ = cell.put(ADMIRALTY, HOUSE, (17, 9), (17, 15))
    _ = cell.put(ADMIRALTY, VILLAGER, *((x, 17) for x in range(8, 16)))
    _ = cell.put(None, OAK, *((x, y) for x in range(2, 8) for y in range(2, 8)))
    _ = cell.put(None, GOLD_MINE, (24, 11), (24, 12))
    _ = cell.put(ADMIRALTY, SCOUT_SHIP, (52, 2), (55, 3))
    boats = cell.put(PERSON, FISHING_BOAT, (54, 20), (56, 21))
    number = cell.number(ADMIRALTY)
    pace = Attack(first=2, pause=2, size=[2, 2])  # The same on every level.
    wishes = Settings(
        town={"villagers": 10, "gather": [30, 60, 10, 0], "builds": {"Dock": 1}},
        trains={"Scout Ship": 4},
        guards=1,
        attack={**pace, "at": ["boats"], "how": "ships"},
        levels={"standard": pace, "hard": pace},
    )
    water = cell.tile(52, 20)
    cell.runs(ADMIRALTY, general(wishes, Leader(number, water), ships=Shipping(water=water)))
    cell.note("2 ships reach your coast", Window(120, 900), there(number, SCOUT_SHIP, cell.area(40, 14, 59, 23))(2))
    cell.must("a Fishing Boat sinks", Window(120, 900), any_of([destroyed(each) for each in boats]))


def quick_wonder(cell: Cell) -> None:
    """In A Wonder of the World a trigger sets your Wonder to a quarter of its time, before you lay the foundation.

    A computer player stands in for you. His ten builders need about 4 minutes if that works, and 15 if not.
    """
    _ = cell.put(HASTY, TOWN_CENTER, (6, 6))
    _ = cell.put(HASTY, VILLAGER, *((x, 10) for x in range(3, 13)))
    number = cell.number(HASTY)
    change = cell.at(1, "set the time of his Wonder")
    wonder_takes(change, number, seconds_for_wonder("ascent-of-egypt-11") or 0)
    plan = Settings(
        town={"villagers": 12, "gather": [50, 50, 0, 0], "wonder": {"after": 1, "wait": 0.5, "latest": 100}}
    )
    cell.runs(HASTY, general(plan, Leader(number)))
    told = cell.at(30, "he may begin")
    _ = told.new_effect.ai_script_goal(ai_script_goal=signal(WONDER_FALLEN, number))
    fields = cell.whole.fields()
    cell.note("his Wonder is begun", Window(30, 600), owns(number, WONDER))
    cell.must(
        "his Wonder stands after 9 minutes",
        Window(30, 570),
        lambda trigger: trigger.new_condition.objects_in_area(
            quantity=1, object_list=WONDER, source_player=number, object_state=FINISHED, **fields
        ),
    )


MARCHES = (
    Entry("tour", "Waves that see nobody take one place after the other", (30, 22), (PERSON, ROAMER), tour),
    Entry(
        "provoked",
        "One hit sends every soldier of our script for the person",
        (42, 20),
        (PERSON, AVENGER),
        provoked,
        ((PERSON, AVENGER),),
    ),
    Entry(
        "rival",
        "Our script fights its rival until it has seen a building of the person",
        (42, 20),
        (PERSON, SEEKER, RIVAL),
        rival,
        ((PERSON, SEEKER), (SEEKER, RIVAL)),
    ),
    Entry(
        "escort", "Warships of our script sail with its transport", SIZE, (PERSON, ESCORT), escort, ((PERSON, ESCORT),)
    ),
    Entry(
        "tribute count",
        "A trigger counts what the person has sent to a computer player",
        (10, 10),
        (PERSON, FRIEND),
        tribute,
    ),
    Entry(
        "reinforcements",
        "Triggers send new soldiers from a camp to a city, and no more than asked",
        (36, 16),
        (PERSON, SENDER),
        reinforcements,
    ),
    Entry(
        "landing and land waves",
        "Our script lands soldiers and then still sends a wave on foot",
        SIZE,
        (PERSON, INVADER),
        both_ways,
        ((PERSON, INVADER),),
    ),
    Entry(
        "naval war",
        "A town with ships sends them across the sea, also while gold lies where it cannot build",
        (60, 24),
        (PERSON, ADMIRALTY),
        naval_war,
        ((PERSON, ADMIRALTY),),
    ),
    Entry(
        "quick wonder",
        "A trigger makes a Wonder go up in a quarter of the time, set before the foundation is laid",
        (44, 28),
        (HASTY,),
        quick_wonder,
    ),
)
