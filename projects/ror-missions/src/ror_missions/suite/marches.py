"""Tests of what the campaigns ask of opponents and triggers, and what only the game can show."""

from collections.abc import Callable
from dataclasses import replace

from ror_missions.changes import seconds_for_wonder
from ror_missions.landing import Landing, by_sea
from ror_missions.opponents import Shipping, general
from ror_missions.reinforcements import March, send_soldiers
from ror_missions.settings import Attack, Settings, Transport
from ror_missions.signals import WONDER_FALLEN, heard_begun, heard_lost, signal
from ror_missions.sources import wonder_takes
from ror_missions.suite.cell import Cell, Window
from ror_missions.suite.entry import FRIEND, PERSON, Entry, Part, ours
from ror_missions.suite.players import FINISHED
from ror_missions.suite.sea import ASHORE, SHIP, SIZE, SOLDIERS, strait
from ror_missions.suite.seen import any_of, destroyed, group_there, has, hurt, owns, there
from ror_missions.waves import Leader
from scenarios.library import Trigger, new_trigger

CLUBMAN, BOWMAN, LIGHT_TRANSPORT, SCOUT_SHIP, BARRACKS, HOUSE = 281, 4, 545, 539, 12, 70
ROAMER, AVENGER, SEEKER, RIVAL = ours("Roamer"), ours("Avenger"), ours("Seeker"), ours("Rival")
ESCORT, SENDER, INVADER = ours("Escort"), ours("Sender"), ours("Invader")
BAND = ours("Band")
RAISER = Part(replace(ours("Raiser", food=1000, wood=1000).seat, gold=1000, stone=1000, age=3))  # The Iron Age.
TOWN_CENTER, VILLAGER, OAK, WONDER = 109, 83, 348, 276
FORGER = Part(replace(ours("Forger", food=2000, wood=2000).seat, gold=2000, age=3))
WATER, DOCK, ARCHERY_RANGE = 1, 45, 87
WAR_GALLEY, COMPOSITE_BOWMAN, BROAD_SWORDSMAN = 21, 492, 75
IMPROVED_BOW, COMPOSITE_BOW, BROAD_SWORD, WAR_GALLEYS = 56, 57, 65, 5  # Technologies of the game's data.
UPGRADED = (  # With the class that all forms of its line have.
    ("War Galley", WAR_GALLEY, 922),
    ("Composite Bowman", COMPOSITE_BOWMAN, 900),
    ("Broad Swordsman", BROAD_SWORDSMAN, 906),
)
# A town with ships, as the Libyans of Naval Warfare have.
ADMIRALTY = Part(replace(ours("Admiralty", food=2000, wood=2000).seat, gold=500, age=1))
GOLD_MINE, FISHING_BOAT = 66, 13
# A town that can pay for a Wonder at once.
HASTY = Part(replace(ours("Hasty", food=1000, wood=1500).seat, gold=1500, stone=1500, age=3))
GOLD, GOLD_TRIBUTE, HIT = 3, 3, 74  # The stock of gold, and fewer hit points than a House has at the start.
# A player's stock with this number plus that of another holds what he has sent to him, as far as the data tell.
SENT_TO = 450


def _settings(pause: float, size: int, at: list[str], attack: Attack) -> Settings:
    """Give an attack with the same pace on every level."""
    pace = Attack(first=attack.get("first", 0.2), pause=pause, size=[size, size])
    return Settings(attack={**attack, **pace, "at": at}, levels={"standard": pace, "hard": pace})


def tour(cell: Cell) -> None:
    """Nobody is to be seen, so a wave goes from one place of the list to the next, and back to the first."""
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
    """He goes for his rival until he sees a building of the person. One beside his camp becomes that of the person."""
    _ = cell.put(SEEKER, CLUBMAN, *((10, y) for y in range(8, 14)))
    (theirs,) = cell.put(RIVAL, HOUSE, (36, 10))
    yours = cell.put(None, HOUSE, (7, 9))  # Clubmen see 4 tiles far.
    number = cell.number(SEEKER)
    wishes = _settings(0.5, 2, ["buildings"], Attack(rival=cell.number(RIVAL)))
    cell.runs(SEEKER, general(wishes, Leader(number, cell.tile(36, 10), person=cell.tile(7, 9))))
    turns = cell.at(90, "a House becomes yours")
    _ = turns.new_effect.change_ownership(
        source_player=0, target_player=cell.number(PERSON), selected_object_ids=yours, flash_object=0
    )
    cell.must("the House of the rival is hit first", Window(10, 89), hurt(theirs, HIT))
    cell.spoils("they hit yours before it was yours", Window(10, 89), hurt(yours[0], HIT))
    cell.must("then they hit your House", Window(100, 300), hurt(yours[0], HIT))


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


def mixed(cell: Cell) -> None:
    """Twice as many Clubmen as Bowmen stand at home. A wave of 6 takes both, about in that share.

    Before, the Clubmen were searched first, and the wave was full before one Bowman came.
    """
    _ = cell.put(PERSON, HOUSE, (38, 7))
    _ = cell.put(BAND, CLUBMAN, *((x, y) for x in (4, 5) for y in range(5, 9)))
    _ = cell.put(BAND, BOWMAN, *((7, y) for y in range(5, 9)))
    number = cell.number(BAND)
    wishes = _settings(30, 6, ["houses"], Attack(first=0.25))
    cell.runs(BAND, general(wishes, Leader(number, cell.tile(36, 7))))
    goal = cell.area(24, 0, 43, 13)
    cell.must("3 Clubmen leave", Window(15, 200), there(number, CLUBMAN, goal)(3))
    cell.must("2 Bowmen leave with them", Window(15, 200), there(number, BOWMAN, goal)(2))
    cell.never("5 Clubmen leave", Window(15, 200), there(number, CLUBMAN, goal)(5))
    cell.never("all 4 Bowmen leave", Window(15, 200), there(number, BOWMAN, goal)(4))


def wonder_sight(cell: Cell) -> None:
    """Which way tells the triggers of a foundation, so that you can be shown its site.

    A computer player begins a Wonder, which stands far from finished when the test ends. Each way says for itself
    whether it has seen it.
    """
    _ = cell.put(RAISER, TOWN_CENTER, (6, 6))
    _ = cell.put(RAISER, VILLAGER, *((x, 10) for x in range(3, 6)))
    number = cell.number(RAISER)
    plan = Settings(
        town={"villagers": 3, "gather": [50, 50, 0, 0], "wonder": {"after": 1, "wait": 0.25, "latest": 0.25}}
    )
    cell.runs(RAISER, general(plan, Leader(number)))

    def asked(**state: int) -> Callable[[Trigger], None]:
        def step(trigger: Trigger) -> None:
            _ = trigger.new_condition.objects_in_area(
                quantity=1, object_list=WONDER, source_player=number, **state, **cell.whole.fields()
            )

        return step

    window = Window(5, 100)
    cell.note("WAY 1, a condition for the state foundation, sees it", window, asked(object_state=0))
    cell.note("WAY 2, a condition for a finished one, sees it", window, asked(object_state=2))
    cell.note("WAY 3, a condition that names no state, sees it", window, asked())
    # The foundation stands by then, so this one must not come true (F-0054).
    stood = Window(20, 100)
    cell.note("WAY 5, a condition that no foundation is there holds", stood, asked(object_state=0, inverted=1))
    cell.must("WAY 4, the script says that it is begun", window, heard_begun(number))


def half_built(cell: Cell) -> None:
    """In The Conquest of Nineveh the Wonder can be destroyed while it is built, and a trigger must hear of it.

    A trigger counts no unfinished building, so the script sends a signal when it is begun and when it is lost.
    """
    _ = cell.put(RAISER, TOWN_CENTER, (6, 6))
    _ = cell.put(RAISER, VILLAGER, *((x, 10) for x in range(3, 13)))
    _ = cell.put(None, OAK, *((x, y) for x in range(2, 14) for y in (1, 2)))
    # His ships make him search for them again and again, as Nineveh does. That once broke the two signals.
    cell.ground(WATER, cell.area(30, 0, 43, 27))
    _ = cell.put(RAISER, DOCK, (31, 14))
    _ = cell.put(RAISER, SCOUT_SHIP, (36, 8), (36, 20))
    number = cell.number(RAISER)
    plan = Settings(
        town={"villagers": 10, "gather": [50, 50, 0, 0], "wonder": {"after": 1, "wait": 0.25, "latest": 0.25}}
    )
    fleet = _settings(0.5, 1, ["warships"], Attack(how="ships", camp=list(cell.tile(40, 14))))
    cell.runs(RAISER, general({**plan, **fleet}, Leader(number), ships=Shipping(water=cell.tile(36, 14))))
    begun = cell.when("his Wonder is begun", heard_begun(number))
    _ = begun.new_condition.timer(timer=10)
    _ = begun.new_effect.kill_object(source_player=number, object_list_unit_id=WONDER, **cell.whole.fields())
    cell.note("a trigger counts the half built one", Window(5, 400), owns(number, WONDER))
    cell.must("the trigger hears that it is begun", Window(5, 400), heard_begun(number))
    cell.must("the trigger hears that it is lost", Window(10, 600), heard_lost(number))


def first_forms(cell: Cell) -> None:
    """In Yamato and Ave Caesar a script asks by the first id for what has been upgraded, and 4 of each are enough.

    It counts by the first id alone, which counts the whole line (F-0048).
    """
    cell.ground(WATER, cell.area(16, 0, 27, 15))
    _ = cell.put(FORGER, TOWN_CENTER, (3, 3))
    _ = cell.put(FORGER, BARRACKS, (3, 11))
    _ = cell.put(FORGER, ARCHERY_RANGE, (10, 11))
    _ = cell.put(FORGER, DOCK, (18, 6))
    _ = cell.put(FORGER, HOUSE, (7, 2), (10, 2), (13, 2), (7, 6))
    number = cell.number(FORGER)
    for technology in (IMPROVED_BOW, COMPOSITE_BOW, BROAD_SWORD, WAR_GALLEYS):
        research = cell.at(1, f"technology {technology}")
        _ = research.new_effect.research_technology(source_player=number, technology=technology)
    trains = {"Scout Ship": 4, "Improved Bowman": 4, "Short Swordsman": 4}
    cell.runs(FORGER, general(Settings(trains=trains), Leader(number)))
    for name, form, group in UPGRADED:  # By class, so that every form counts.
        cell.note(f"a {name} came", Window(5, 600), owns(number, form))
        cell.must(f"4 of the {name} line come", Window(5, 600), group_there(number, group, cell.whole)(4))
        cell.never(f"a fifth of the {name} line comes", Window(5, 660), group_there(number, group, cell.whole)(5))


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
    Entry("tour", "A wave that sees nobody goes from one place to the next", (30, 22), (PERSON, ROAMER), tour),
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
    Entry("mixed wave", "A wave of a mixed army holds each kind", (44, 14), (PERSON, BAND), mixed, ((PERSON, BAND),)),
    Entry(
        "Wonder sight",
        "Which way tells the triggers of a Wonder that is only begun",
        (28, 16),
        (RAISER,),
        wonder_sight,
    ),
    Entry(
        "Wonder lost half built",
        "A script tells the triggers that its Wonder is begun, and that the half built one fell",
        (44, 28),
        (RAISER,),
        half_built,
    ),
    Entry(
        "first forms",
        "Our script gets the upgraded unit by the first id, and counts it against its limit",
        (28, 16),
        (FORGER,),
        first_forms,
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
