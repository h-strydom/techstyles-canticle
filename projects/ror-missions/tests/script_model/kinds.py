"""The classes of the game by which our scripts search, by the numbers that stand in them (our_scripts.py)."""

FOOT, ARCHERS, HORSE, RIDING_ARCHERS, SIEGE, SHIPS, TRANSPORT = 906, 900, 912, 936, 913, 922, 920
VILLAGER, BUILDING, PRIEST, SCOUT, SLINGER = 904, 903, 918, 947, 944
_NAMES = {
    FOOT: "Clubman,Axeman,Short Swordsman,Broad Swordsman,Long Swordsman,Hoplite,Phalanx,Centurion,Legion",
    ARCHERS: "Bowman,Improved Bowman,Composite Bowman",
    RIDING_ARCHERS: "Elephant Archer,Chariot Archer,Horse Archer,Heavy Horse Archer",
    HORSE: "Cavalry,Heavy Cavalry,Cataphract,Chariot,Scythe Chariot,Camel Rider,War Elephant,Armored Elephant",
    SIEGE: "Stone Thrower,Catapult,Heavy Catapult,Ballista,Helepolis",
    SHIPS: "Scout Ship,War Galley,Trireme,Catapult Trireme,Fire Galley,Cleopatra's Barge",
    TRANSPORT: "Light Transport,Heavy Transport",
    SCOUT: "Scout",
    SLINGER: "Slinger",
    PRIEST: "Priest",
    VILLAGER: "Villager",
}
CLASS = {name: kind for kind, names in _NAMES.items() for name in names.split(",")}
SOLDIERS = frozenset({FOOT, ARCHERS, HORSE, RIDING_ARCHERS, SLINGER})
FIGHTERS = SOLDIERS | {SIEGE, SHIPS, SCOUT, PRIEST}
# A count of one id holds its whole upgrade line (F-0048). A search finds only the id itself.
_LINES = (
    ("Clubman", "Axeman"),
    ("Short Swordsman", "Broad Swordsman", "Long Swordsman"),
    ("Hoplite", "Phalanx", "Centurion"),
    ("Improved Bowman", "Composite Bowman"),
    ("Cavalry", "Heavy Cavalry", "Cataphract"),
    ("Chariot", "Scythe Chariot"),
    ("Stone Thrower", "Catapult"),
    ("War Elephant", "Armored Elephant"),
    ("Scout Ship", "War Galley", "Trireme"),
    ("Light Transport", "Heavy Transport"),
)
LINE = {name: line[0] for line in _LINES for name in line}

# Where a man of this class comes out of training. Who has no such building trains beside his home.
YARDS = {
    FOOT: "Barracks",
    SLINGER: "Barracks",
    ARCHERS: "Archery Range",
    RIDING_ARCHERS: "Archery Range",
    HORSE: "Stable",
    SCOUT: "Stable",
    SIEGE: "Siege Workshop",
    SHIPS: "Dock",
    TRANSPORT: "Dock",
    PRIEST: "Temple",
}
