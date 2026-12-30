"""What the script of an opponent waits for, and the triggers that tell it.

A script cannot see what the person owns, or whose Wonder fell, so a trigger sends a number. The
number reaches every computer player, so it holds the one for whom it is meant.

The other way round, a trigger cannot see an unfinished building. So a script that builds a Wonder sends a signal when
it is begun, and one when it is lost.
"""

from collections.abc import Callable

from ror_missions.allowed import WONDER
from ror_missions.conversion import switched
from ror_missions.goals import ENEMY, label, you
from ror_missions.joined import MIDDLE, SHOWN
from ror_missions.land_side import start_side
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.our_scripts import script
from ror_missions.settings import Settings, Town, all_settings
from ror_missions.wonder_hold import holding
from ror_missions.wonder_price import keep_minute
from ror_missions.wonder_sites import turns
from scenarios.library import Scenario, Trigger, new_trigger

TOWN, WONDER_FALLEN, WAR, MOVED = 10, 20, 30, 40  # The number of the player is added.
BEGUN, LOST = 50, 60  # Signals that a script sends about its Wonder. The number of the player is added.
CUT_OFF, JOINED = 70, 80  # You have no building on the side on which you start, or have one there. Plus the number.
BUILDING = 2  # The type of objects in a condition.
STEPS = 100  # Ten for each step of an army that grows, and the number of the player.
BESIDE = 8  # Tiles around a place.
SETTLED = 2  # Seconds. So late the stances of the start are set for sure.
SET, ADD = 1, 2
CHANGE_VARIABLE = 56  # The effect in a trigger.
CENTER = 109  # The one that stands from the start. Villagers build the others.
# A player who is named after a city, a country or one person has no article.
CITIES = frozenset(
    {
        *(
            "Nineveh",
            "Athens",
            "Babylon",
            "Carthage",
            "Larissa",
            "Nimrud",
            "Rome",
            "Susa",
            "Syracuse",
            "Tiryns",
            "Troy",
        ),
        *("Artaxiad Armenia", "Lower Egypt", "Macedonia", "Persia", "Pontus", "Shikoku", "Yamhad"),
        *("Cassivellaunus", "Cleopatra", "Crassus", "Emperor Kobun", "Galba", "Hannibal", "Hasdrubal", "Marc Antony"),
        *("Metellus Scipio", "Otho", "Pompey", "Queen Zenobia", "Ramesses", "Regulus", "Vercingetorix", "Vitellius"),
    }
)
PEOPLES = frozenset({"Huns"})  # A name in the plural.


def signal(kind: int, number: int) -> int:
    return kind + number


def step_signal(step: int, number: int) -> int:
    return STEPS + 10 * step + number


def wonder(number: int, places: list[tuple[int, int]], *, paid: bool, follows: bool) -> str:
    """Return the part of a script that builds a Wonder at its minute.

    With `follows` it comes sooner when the one before it has fallen.
    """
    text = script("general/wonder").replace("wonder-signal", str(signal(WONDER_FALLEN, number)))
    if not follows:
        text = "(defrule".join(rule for rule in text.split("(defrule") if "event-detected" not in rule)
    return "\n".join([text, turns(places), *([holding()] if paid else [])])


def watch(number: int) -> str:
    """Return the part of a script that tells when its Wonder is begun, and when it is lost."""
    text = script("general/wonder-watch").replace("begun-signal", str(signal(BEGUN, number)))
    return text.replace("lost-signal", str(signal(LOST, number)))


def builds_wonder(mission: str, number: int) -> bool:
    """See whether the script of a player builds a Wonder, and so tells about it."""
    town = all_settings().get(mission, {}).get(str(number), {}).get("town", {})
    return "wonder" in town or "monument" in town


def heard_begun(number: int) -> Callable[[Trigger], None]:
    return lambda trigger: _heard(trigger, signal(BEGUN, number))


def heard_lost(number: int) -> Callable[[Trigger], None]:
    return lambda trigger: _heard(trigger, signal(LOST, number))


def _heard(trigger: Trigger, number: int) -> None:
    _ = trigger.new_condition.ai_signal(ai_signal=number)


def unused_variable(scenario: Scenario) -> int:
    """Return the number of a variable that no trigger changes yet."""
    used = [
        effect.variable
        for trigger in scenario.trigger_manager.triggers
        for effect in trigger.effects
        if effect.effect_type == CHANGE_VARIABLE
    ]
    return max(used, default=-1) + 1


def keep_begun(scenario: Scenario, number: int, variable: int) -> None:
    """Keep a variable at 1 while the Wonder of a player is begun and not lost."""
    for says, step, value in (
        ("has begun a Wonder", heard_begun(number), 1),
        ("has lost his Wonder", heard_lost(number), 0),
        ("is defeated, and his Wonder counts no more", _defeated(number), 0),
    ):
        heard = new_trigger(scenario, f"player {number} {says}")
        step(heard)
        _ = heard.new_effect.change_variable(quantity=value, operation=SET, variable=variable)


def keep_had(scenario: Scenario, number: int, variable: int) -> None:
    """Set a variable to 1 once a player has begun his Wonder, or can build none any more."""
    for says, step in (("he has begun it", heard_begun(number)), ("he is defeated", _defeated(number))):
        heard = new_trigger(scenario, f"player {number} has had his Wonder, {says}")
        step(heard)
        _ = heard.new_effect.change_variable(quantity=1, operation=SET, variable=variable)


def _announce(scenario: Scenario, person: int, player: Player) -> None:
    """Say in the middle of the screen that he has begun a Wonder."""
    name = player.name.replace("\u00a0", " ")
    who = name if name in CITIES else f"The {name}"
    has = "have" if name in PEOPLES else "has"
    said = new_trigger(scenario, f"{label(player)} has begun a Wonder: you are told")
    heard_begun(player.number)(said)
    _ = said.new_effect.display_instructions(
        source_player=person,
        display_time=SHOWN,
        instruction_panel_position=MIDDLE,
        message=f"{who} {has} begun a Wonder.",
    )


def _defeated(number: int) -> Callable[[Trigger], None]:
    def step(trigger: Trigger) -> None:
        _ = trigger.new_condition.player_defeated(source_player=number)

    return step


def _send(trigger: Trigger, number: int) -> None:
    _ = trigger.new_effect.ai_script_goal(ai_script_goal=number)


def _centers() -> tuple[int, ...]:
    return (CENTER, *switched(("Town Center",), "buildings"))


def _town(scenario: Scenario, person: int, number: int) -> None:
    for form in _centers():
        seen = new_trigger(scenario, f"player {number} hears that you have a Town Center ({form})")
        _ = seen.new_condition.own_objects(quantity=1, object_list=form, source_player=person)
        _send(seen, signal(TOWN, number))


def _war(scenario: Scenario, person: int, number: int) -> None:
    """Tell a player that he is at war with the person. He sees him as an enemy only then."""
    war = new_trigger(scenario, f"player {number} hears that you are at war")
    _ = war.new_condition.timer(timer=SETTLED)
    _ = war.new_condition.diplomacy_state(quantity=ENEMY, source_player=number, target_player=person)
    _send(war, signal(WAR, number))


def _gift(scenario: Scenario, number: int, town: Town) -> None:
    """Give what a town could not begin without: food for its first villagers, or wood for its ships."""
    food = ("food for his first villagers", 0, town.get("food", 0))
    wood = ("wood for his ships", 1, town.get("wood", 0))
    for what, resource, amount in (food, wood, ("stone for his Slingers", 2, town.get("stone", 0))):
        if amount:
            gift = new_trigger(scenario, f"player {number} has {what}")
            _ = gift.new_condition.timer(timer=SETTLED)
            _ = gift.new_effect.modify_resource(
                quantity=amount, tribute_list=resource, source_player=number, operation=ADD
            )


def _wonder(scenario: Scenario, original: Original, mission: str, player: Player) -> None:
    """Tell a player that the Wonder of another has fallen, or that the other is defeated before he had one.

    When the other one builds it with his script, a half built one counts as well.
    """
    mine: dict[str, Settings] = all_settings()[mission]
    town = mine[str(player.number)].get("town", {})
    if "after" not in town.get("wonder", {}):  # Its minute is fixed.
        keep_minute(scenario, (player.number, label(player)), town, [], heard_begun(player.number))
        return
    before = int(mine[str(player.number)].get("town", {}).get("wonder", {})["after"])
    waited = mine.get(str(before), {}).get("town", {}).get("wonder")
    earlier, told = int(waited["after"]) if waited else None, builds_wonder(mission, before)
    (form,) = switched((WONDER,), "buildings")
    number, name = player.number, label(player)
    stands = any(object_name(thing.kind) == WONDER for thing in original.players[before - 1].objects)
    gone = new_trigger(scenario, f"{name} hears that the Wonder of player {before} has fallen")
    if told and not stands:
        heard_lost(before)(gone)
    else:
        _ = gone.new_condition.own_fewer_objects(quantity=0, object_list=form, source_player=before)
    _send(gone, signal(WONDER_FALLEN, number))
    if stands:
        keep_minute(scenario, (number, name), mine[str(number)].get("town", {}), [gone], heard_begun(number))
        return
    if not told:
        gone.enabled = False  # At first he has none, and that is no fall.
        begun = new_trigger(scenario, f"player {before} has a Wonder")
        _ = begun.new_condition.own_objects(quantity=1, object_list=form, source_player=before)
        _ = begun.new_effect.activate_trigger(trigger_id=gone.trigger_id)
    beaten = new_trigger(scenario, f"{name} hears that player {before} is defeated")
    _ = beaten.new_condition.player_defeated(source_player=before)
    if earlier is not None:  # Nobody is next as long as the Wonder that he waited for stands.
        _ = beaten.new_condition.own_fewer_objects(quantity=0, object_list=form, source_player=earlier)
    _send(beaten, signal(WONDER_FALLEN, number))
    keep_minute(scenario, (number, name), mine[str(number)].get("town", {}), [gone, beaten], heard_begun(number))


def _moved(scenario: Scenario, person: int, number: int, place: list[int]) -> None:
    """Tell a player that the person has a Town Center at a place."""
    x, y = place
    for form in _centers():
        there = new_trigger(scenario, f"player {number} hears that you have moved ({form})")
        _ = there.new_condition.objects_in_area(
            quantity=1,
            source_player=person,
            object_list=form,
            area_x1=x - BESIDE,
            area_y1=y - BESIDE,
            area_x2=x + BESIDE,
            area_y2=y + BESIDE,
        )
        _send(there, signal(MOVED, number))


def _sides(scenario: Scenario, original: Original, number: int) -> None:
    """Tell a player again and again whether the person has a building on the side of the water where he starts."""
    person = you(original)
    areas = start_side(original, person)
    cut = new_trigger(scenario, f"player {number} hears that you have no building on your first side")
    for x1, y1, x2, y2 in areas:
        _ = cut.new_condition.own_fewer_objects(
            quantity=0,
            object_type=BUILDING,
            source_player=person.number,
            area_x1=x1,
            area_y1=y1,
            area_x2=x2,
            area_y2=y2,
        )
    _send(cut, signal(CUT_OFF, number))
    joined = new_trigger(scenario, f"player {number} hears that you have a building on your first side")
    for place, (x1, y1, x2, y2) in enumerate(areas):
        if place:
            _ = joined.new_condition.or_()
        _ = joined.new_condition.objects_in_area(
            quantity=1,
            object_type=BUILDING,
            source_player=person.number,
            area_x1=x1,
            area_y1=y1,
            area_x2=x2,
            area_y2=y2,
        )
    _send(joined, signal(JOINED, number))
    cut.looping = joined.looping = True


def tell(scenario: Scenario, original: Original, mission: str) -> None:
    """Write the triggers for everything that a script of this mission waits for."""
    mine: dict[str, Settings] = all_settings().get(mission, {})
    for player in original.players:
        his = mine.get(str(player.number), {})
        attack = his.get("attack", {})
        if attack.get("after") == "town":
            _town(scenario, you(original).number, player.number)
        if attack.get("after") == "war":
            _war(scenario, you(original).number, player.number)
        if place := his.get("landing", {}).get("moved"):
            _moved(scenario, you(original).number, player.number, place)
            if not attack.get("how"):
                _sides(scenario, original, player.number)
        _gift(scenario, player.number, his.get("town", {}))
        if builds_wonder(mission, player.number):
            _announce(scenario, you(original).number, player)
        if "wonder" in his.get("town", {}):
            _wonder(scenario, original, mission, player)
