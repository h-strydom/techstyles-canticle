"""Gives the Horse Archers and Composite Bowmen of the person more damage against buildings, by triggers alone.

A trigger gives the unit an attack against a class of armour that only buildings have. A unit lacks both classes, so
attribute 161 adds each one first (F-0011). Buildings and walls have the class 11. Towers have it too, with 90 armour,
so they need the class 21, which no wall and no house has. So each building takes the damage once.

Of an arrow against a building Return of Rome takes only a fifth, of these attacks too. The game's data holds no such
number. It was measured in version 1107 (tries.md, try 113). So the attack is five times what the building is to lose.
"""

from ror_missions.settings import RESEARCHES, rome_id
from scenarios.library import Scenario, Trigger, new_trigger

BUILDINGS, TOWERS = 11, 21  # Classes of armour.
ATTACK, ADD_ATTACK_TYPE = 9, 161  # Attributes of a unit.
SET = 1  # Not "add": no unit has these attacks, and a second run must not count twice.
ARROW_PARTS = 5  # A building loses one part of this many of an arrow.
SHOOTERS = ("Composite Bowman", "Horse Archer", "Heavy Horse Archer")


def hit_buildings_harder(scenario: Scenario, person: int, damage: int) -> None:
    """Let each building lose this much more to each arrow of the person. 0 adds nothing.

    It changes the kind of unit of this player, so those who come later have it too.
    """
    if not damage:
        return
    start = new_trigger(scenario, "Your mounted and composite archers hurt buildings")
    _ = start.new_condition.timer(timer=1)
    for name in SHOOTERS:
        _give(start, person, rome_id(name), damage)
    # F-0010: a man who was upgraded keeps his old number, here that of the Improved Bowman, who gets nothing before.
    # A Horse Archer who becomes a heavy one keeps a number that has it already.
    later = new_trigger(scenario, "Your Improved Bowmen who became Composite Bowmen hurt buildings")
    _ = later.new_condition.research_technology(source_player=person, technology=RESEARCHES["Composite Bow"])
    _give(later, person, rome_id("Improved Bowman"), damage)


def _give(trigger: Trigger, person: int, kind: int, damage: int) -> None:
    for armour in (BUILDINGS, TOWERS):
        _ = trigger.new_effect.modify_attribute(
            quantity=armour,
            object_list_unit_id=kind,
            source_player=person,
            operation=SET,
            object_attributes=ADD_ATTACK_TYPE,
        )
        _ = trigger.new_effect.modify_attribute(
            armour_attack_quantity=damage * ARROW_PARTS,
            armour_attack_class=armour,
            object_list_unit_id=kind,
            source_player=person,
            operation=SET,
            object_attributes=ATTACK,
        )
