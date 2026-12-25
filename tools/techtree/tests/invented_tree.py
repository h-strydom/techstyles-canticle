"""A small game of our own. Nothing in it comes from a real one."""

from techtree.tree import FOOD, GOLD, WOOD, Age, Change, Command, People, Place, Technology, Thing, Tree

CENTER, FOUNDATION, BUILDER, VILLAGER = 10, 11, 12, 13
RANGE, RANGE_2, FORT, SHED, GRAND_RANGE = 20, 21, 40, 45, 46
SLINGER, SLING_MASTER, THROWER, GUARD, CAPTIVE, SCOUT, OLD_SCOUT = 30, 31, 32, 41, 42, 43, 44
AGE_1, AGE_2, AGE_3 = 1, 2, 3
RANGE_BUILT, SHED_BUILT, FORT_BUILT = 50, 51, 53
SLINGS, GRAIN, OATH, LEFT, RIGHT, CLOSING, TWO_BUILDINGS = 60, 61, 62, 63, 64, 65, 66
FIELD, BLUE_FIELD, LEVY, RISEN, FAR_THROWER = 22, 23, 48, 49, 33  # Only the Blues have these.
REVOLT, FAR_THROWS, STRANGE_GIFT, EARLY_CENTER = 90, 91, 92, 93
BUILT = Place(BUILDER, 20)


def on(thing: int, how: int = 1) -> Command:
    return Command(2, thing, how, -1, 0.0)


def upgrade(old: int, new: int) -> Command:
    return Command(3, old, new, -1, 0.0)


def resource(number: int) -> Command:
    return Command(1, number, -1, -1, 1.0)


def lacks(technology: int) -> Command:
    return Command(102, -1, -1, -1, float(technology))


THINGS = {
    CENTER: Thing("Center", "buildings", becomes=(FOUNDATION,)),
    FOUNDATION: Thing("Center", "buildings", places=(BUILT,), cost={WOOD: 100}, becomes=(CENTER,)),
    BUILDER: Thing("Builder", places=(Place(CENTER, 5),)),
    VILLAGER: Thing("Villager", kind=4, places=(Place(CENTER, 10),), cost={FOOD: 50}, on=True),
    RANGE: Thing("Range", "buildings", places=(BUILT,), cost={WOOD: 60}, on=True, starts=RANGE_BUILT),
    RANGE_2: Thing("Range", "buildings", places=(BUILT,), cost={WOOD: 60}, starts=RANGE_BUILT),
    FORT: Thing("Fort", "buildings", places=(Place(BUILDER, 90),), cost={WOOD: 300}, starts=FORT_BUILT),
    SHED: Thing("Shed", "buildings", places=(BUILT,), cost={WOOD: 30}, on=True, starts=SHED_BUILT),
    GRAND_RANGE: Thing("Grand Range", "buildings", places=(BUILT,), cost={WOOD: 90}, starts=RANGE_BUILT),
    SLINGER: Thing("Slinger", kind=1, places=(Place(RANGE, 8),), cost={FOOD: 40}, on=True),
    SLING_MASTER: Thing("Sling Master", kind=1, places=(Place(RANGE, 8),), cost={FOOD: 40}),
    THROWER: Thing("Thrower", kind=1, places=(Place(RANGE, 9), Place(-1, 9)), cost={FOOD: 45}),
    GUARD: Thing("Guard", places=(Place(FORT, 12), Place(-1, 14)), cost={GOLD: 70}),
    CAPTIVE: Thing("Captive", places=(Place(FORT, 30),), cost={FOOD: 1}),
    SCOUT: Thing("Scout", places=(Place(SHED, 7),), cost={FOOD: 20}),
    OLD_SCOUT: Thing("Old Scout", places=(Place(SHED, 7),), cost={FOOD: 20}),
    FIELD: Thing("Field", "buildings", places=(BUILT,), cost={WOOD: 10}),
    BLUE_FIELD: Thing("Blue Field", "buildings", places=(BUILT,), cost={WOOD: 10}, button=False),
    LEVY: Thing("Levy", places=(Place(RANGE, 5),), cost={FOOD: 30}),
    RISEN: Thing("Levy (Risen)", places=(Place(-1, 5),), cost={FOOD: 30}),
    FAR_THROWER: Thing("Far Thrower", kind=1, places=(Place(RANGE, 9),), cost={FOOD: 45}),
}
TECHNOLOGIES = {
    AGE_1: Technology("First Age"),
    AGE_2: Technology(
        "Second Age", (AGE_1, TWO_BUILDINGS), 2, (Place(CENTER, 100),), {FOOD: 400}, does=(upgrade(RANGE, RANGE_2),)
    ),
    AGE_3: Technology("Third Age", (AGE_2,), 1, (Place(CENTER, 150),), {FOOD: 800, GOLD: 200}),
    TWO_BUILDINGS: Technology("", (RANGE_BUILT, SHED_BUILT, FORT_BUILT), 2),
    RANGE_BUILT: Technology(""),
    SHED_BUILT: Technology(""),
    FORT_BUILT: Technology(""),
    70: Technology("", (AGE_2,), 1, does=(on(THROWER),)),
    71: Technology("", (AGE_3,), 1, does=(on(FORT),)),
    72: Technology("", (FORT_BUILT,), 1, people=1, does=(on(GUARD, -1),)),
    73: Technology("", (AGE_2,), 1, does=(on(OLD_SCOUT),)),
    74: Technology("", (AGE_2,), 1, does=(upgrade(OLD_SCOUT, SCOUT),)),
    75: Technology("", (AGE_2,), 1, cost={FOOD: 1}, does=(on(CAPTIVE),)),  # Has a price and no place: never.
    76: Technology("", (AGE_2,), 1, mode=8, does=(on(CAPTIVE),)),
    77: Technology("", mode=1, people=2, does=(upgrade(RANGE, GRAND_RANGE),)),  # The Greens build another one.
    SLINGS: Technology(
        "Slings", (AGE_2,), 1, (Place(RANGE, 30),), {FOOD: 100, GOLD: 50}, does=(upgrade(SLINGER, SLING_MASTER),)
    ),
    GRAIN: Technology("Grain", (AGE_2,), 1, (Place(SHED, 25),), {FOOD: 75}, does=(Command(5, -1, 1, 100, 0.5),)),
    OATH: Technology("Oath", (AGE_3,), 1, (Place(FORT, 40),), {FOOD: 200}, 1, does=(Command(7, GUARD, FORT, 3, 0.0),)),
    LEFT: Technology("Left Hand", (AGE_3,), 1, (Place(FORT, 40),), {FOOD: 10}, does=(lacks(LEFT), lacks(RIGHT))),
    RIGHT: Technology("Right Hand", (AGE_3,), 1, (Place(FORT, 40),), {FOOD: 10}, does=(lacks(LEFT), lacks(RIGHT))),
    CLOSING: Technology("Closing", (SLINGS,), 1, (Place(RANGE, 5),), {FOOD: 5}),
    78: Technology("", (SLINGS,), 1, does=(lacks(CLOSING),)),
    REVOLT: Technology(
        "Revolt", (AGE_1,), 1, (Place(CENTER, 9),), {FOOD: 9}, 3, does=(on(LEVY), upgrade(VILLAGER, RISEN))
    ),
    FAR_THROWS: Technology(
        "Far Throws", (AGE_2,), 1, (Place(RANGE, 9),), {FOOD: 9}, 3, does=(upgrade(THROWER, FAR_THROWER),)
    ),
    STRANGE_GIFT: Technology("Strange Gift", (AGE_2,), 1, (Place(SHED, 9),), people=3, does=(resource(999),)),
    # It says nothing about the Center. The game itself lets who has this resource build one.
    EARLY_CENTER: Technology("", (AGE_2,), 1, people=3, does=(resource(218),)),
    94: Technology("", (RANGE_BUILT,), 1, people=3, does=(on(FIELD), on(BLUE_FIELD))),
    # Throwers are made at one more place, behind the last one.
    95: Technology(
        "", people=3, does=(Command(5, THROWER, -1, 158, 32767.0), Command(0, THROWER, -1, 42, float(SHED)))
    ),
    96: Technology("", (AGE_2,), 1, cost={FOOD: 1}, people=3, does=(on(CAPTIVE),)),
    97: Technology("", (AGE_3,), 1, people=3, does=(Command(101, 96, 0, 0, 0.0),)),  # Takes the price away.
}
PEOPLES = {
    "Reds": People(
        1,
        # The first Grain is free, and guards are made at the Range from the start.
        (Command(101, GRAIN, -1, 0, 0.0), Command(103, GRAIN, -1, 0, 0.0), lacks(LEFT)),
        (Command(18, CLOSING, 12, -1, 1.0),),
        inside="RED-CIV",
    ),
    "Greens": People(
        2,
        (lacks(SLINGS), Command(0, GUARD, -1, 158, 1.0), Command(0, GUARD, -1, 42, float(RANGE)), on(SHED, 0)),
        changes={THROWER: Change(on=True, places=(Place(RANGE, 4),))},
        inside="GREEN-CIV",
    ),
    "Blues": People(3, inside="BLUE-CIV"),
}


def invented() -> Tree:
    return Tree(
        "invented",
        "no file",
        (Age("First Age", AGE_1), Age("Second Age", AGE_2, 75), Age("Third Age", AGE_3)),
        CENTER,
        FOUNDATION,
        BUILDER,
        (VILLAGER,),
        THINGS,
        TECHNOLOGIES,
        PEOPLES,
    )
