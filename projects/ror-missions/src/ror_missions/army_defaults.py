"""The steps of an opponent with a town who attacks, when opponents.json names none: one table for all missions.

His own kinds grow along their lines, and weapons, armour and shields come step by step, as far as his people and his
ages allow. The technologies cost him nothing, as triggers give them (sure.py). No minute, size or target of a wave
changes. An entry `army` in opponents.json takes the place of this table, and an empty one leaves him as he is.
"""

from dataclasses import dataclass

from ror_missions.bowmen import with_bowmen
from ror_missions.cursor import UnreadableError
from ror_missions.limits import later_forms, researched_at
from ror_missions.names import civilization_name, object_name
from ror_missions.originals import AGES, Player
from ror_missions.settings import RESEARCHES, Settings, Step, rome_id
from ror_missions.tree import our_tree, reach

MINUTES = (15, 20, 25, 30)  # Of each step on Moderate. On Standard the last one is at minute 45.
APART = 2  # Minutes between two steps of an opponent whose first wave is late.
TOOL, BRONZE, IRON = 1, 2, 3
SWORDS = ("Clubman", "Short Swordsman", "Broad Swordsman")
FOOT = (*SWORDS, "Slinger", "Hoplite")
RIDERS = ("Scout", "Chariot", "Cavalry", "War Elephant", "Camel Rider")
MELEE = (*SWORDS, "Hoplite", *RIDERS)
BOWS = ("Bowman", "Improved Bowman", "Composite Bowman", "Chariot Archer", "Horse Archer", "Elephant Archer")


@dataclass(frozen=True)
class Upgrade:
    step: int
    name: str  # As opponents.py knows it.
    kinds: tuple[str, ...]  # Whoever trains one of these wants it.
    age: int
    first: str = ""  # What has to be researched before it.
    called: str = ""  # The name in the original, when it differs.


@dataclass(frozen=True)
class Newer:
    """A kind that is trained in place of an older one. He pays for it as for any soldier."""

    step: int
    kind: str
    old: str
    research: Upgrade | None = None


UPGRADES = (
    Upgrade(1, "Battle Axe", ("Clubman",), TOOL, called="Axeman"),
    Upgrade(1, "Toolworking", MELEE, TOOL),
    Upgrade(1, "Leather Armor for Infantry", FOOT, TOOL),
    Upgrade(1, "Leather Armor for Archers", BOWS, TOOL),
    Upgrade(1, "Leather Armor for Cavalry", RIDERS, TOOL),
    Upgrade(2, "Scale Armor for Infantry", FOOT, BRONZE, first="Leather Armor for Infantry"),
    Upgrade(2, "Scale Armor for Archers", BOWS, BRONZE, first="Leather Armor for Archers"),
    Upgrade(2, "Scale Armor for Cavalry", RIDERS, BRONZE, first="Leather Armor for Cavalry"),
    Upgrade(2, "War Galley", ("Scout Ship",), BRONZE),
    Upgrade(3, "Broad Sword", ("Short Swordsman",), BRONZE, called="Broad Swordsman"),
    Upgrade(3, "Metalworking", MELEE, BRONZE, first="Toolworking"),
    Upgrade(3, "Bronze Shield", FOOT, BRONZE),
    Upgrade(3, "Composite Bow", ("Improved Bowman",), BRONZE, called="Composite Bowman"),
    Upgrade(
        4, "Long Sword", ("Short Swordsman", "Broad Swordsman"), IRON, first="Broad Sword", called="Long Swordsman"
    ),
    Upgrade(4, "Heavy Cavalry", ("Cavalry",), IRON),
    Upgrade(4, "Phalanx", ("Hoplite",), IRON),
    Upgrade(4, "Trireme", ("Scout Ship", "War Galley"), IRON, first="War Galley"),
    Upgrade(4, "Catapult", ("Stone Thrower",), IRON),
    Upgrade(4, "Iron Shield", FOOT, IRON, first="Bronze Shield"),
)
NEWER = (
    Newer(2, "Short Swordsman", "Clubman"),
    Newer(2, "Improved Bowman", "Bowman", Upgrade(2, "Improved Bow", (), BRONZE, called="Improved Bowman")),
)


@dataclass
class _Choice:
    """What he can have."""

    age: int
    can: set[str]
    buildings: set[int]  # Those that stand or are built, in all their forms.
    gold: bool  # Whether he has gold for newer kinds. Whoever builds a Wonder keeps his for it.

    def takes(self, upgrade: Upgrade) -> bool:
        if upgrade.age > self.age or (upgrade.called or upgrade.name) not in self.can:
            return False
        first = researched_at(RESEARCHES[upgrade.name])
        return bool(self.buildings & {first, *later_forms(first)})


def _choice(settings: Settings, player: Player) -> _Choice:
    town = settings.get("town", {})
    start = AGES.index(player.age)
    age = max((start, *(AGES.index(name) for name in town.get("ages", {}))))
    makers = {"Barracks", "Archery Range", "Stable", "Storage Pit", "Siege Workshop", "Academy", "Dock"}
    there = {object_name(thing.kind) for thing in player.objects} & makers  # Also one that he may not build.
    there |= set(town.get("builds", {})) | ({"Storage Pit"} - set(player.switched_off))  # His town builds those.
    people = civilization_name(player.civilization)
    if people not in our_tree().lacking:  # A name in another spelling would lack nothing.
        raise UnreadableError(f"We do not know the people `{people}`.")
    found = reach(people, age, player.switched_off, there)
    buildings = {rome_id(name) for name in there}
    gold = bool(town.get("gather", [0, 0, 0])[2]) and "wonder" not in town
    return _Choice(age, {name for kind in found.things for name in kind}, buildings, gold)


def steps(settings: Settings, player: Player) -> list[Step]:
    """Give the steps of the table that fit him."""
    attack, trains = settings.get("attack", {}), settings.get("trains", {})
    if "town" not in settings or not attack or "follows" in attack or player.age not in AGES[: IRON + 1]:
        return []  # Who starts after the Iron Age has all upgrades.
    choice = _choice(settings, player)
    kinds, done = set(trains), set(settings.get("researches", []))
    found, minute_before = list[Step](), attack.get("first", 0) + 1 - APART
    for number, minute in enumerate(MINUTES, start=1):
        researches, instead = list[str](), dict[str, str]()
        for newer in (each for each in NEWER if each.step == number):
            fits = newer.old in kinds and newer.kind not in kinds and newer.kind in choice.can
            if fits and choice.gold and choice.age >= BRONZE and (not newer.research or choice.takes(newer.research)):
                instead[newer.kind] = newer.old
                researches += [newer.research.name] if newer.research else []
        kinds |= set(instead)
        for upgrade in (each for each in UPGRADES if each.step == number):
            wanted = kinds & set(upgrade.kinds) and upgrade.name not in done
            if wanted and (not upgrade.first or upgrade.first in done) and choice.takes(upgrade):
                researches.append(upgrade.name)
                done.add(upgrade.name)
        done |= set(researches)
        if researches or instead:
            minute_before = max(minute, minute_before + APART)
            step = Step(minute=minute_before, researches=researches)
            found.append({**step, "instead": instead} if instead else step)
    return found


def with_army(settings: Settings, player: Player) -> Settings:
    """Return the settings with those who shoot (bowmen.py), and with the steps of the table or their own."""
    return with_steps(with_bowmen(settings, player), player)


def with_steps(settings: Settings, player: Player) -> Settings:
    """Return the settings with the steps of the table or their own, and nobody added who shoots."""
    if "army" in settings or not (found := steps(settings, player)):
        return settings
    return {**settings, "army": found}
