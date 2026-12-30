"""An opponent of ours who is beaten gives up, so that nobody has to hunt his last house.

The owner, 2026-12-29: "no production buildings should also cause a resign. What happens now is it has a full complete
town, but no units, no resources, no villagers and it stays in until you defeat every house." The rule in words is in
rules/README.md. Who gives up counts as defeated (F-0053), so it wins no mission that a defeat does not win.
"""

from ror_missions.changes import reinforcements, tribute
from ror_missions.conversion import switched
from ror_missions.goals import ENEMY, you
from ror_missions.joined import MIDDLE, SHOWN
from ror_missions.limits import later_forms
from ror_missions.names import object_name
from ror_missions.originals import Original
from ror_missions.our_scripts import Rules
from ror_missions.production import TRAINS_AT
from ror_missions.settings import Settings, all_settings, rome_id
from ror_missions.signals import CITIES
from scenarios.library import Scenario, new_trigger

SIGNAL = 90  # The number of the player is added. See signals.py for the others.
TRAINERS = (
    *("Town Center", "Barracks", "Archery Range", "Stable", "Siege Workshop", "Temple", "Academy"),
    *("Government Center", "Dock"),
)
HELD = frozenset({"War Chest", "Artifact", "Ruins"})  # Whether one can take it from who resigned is not yet seen.
FIRST_MINUTES = 300  # Seconds in which nobody gives up.
SOON, LATE = 60, 180  # So long it must be true. LATE: he may still have a stock or some soldiers.
FEW = 2  # So many soldiers and so many warships a beaten player may still have.
VILLAGER_PRICE = 50
TOLD = 3  # Seconds between the message and his leaving, so that the trigger hears him.
QUITS = "; One who gives up at a set time, with our words."  # The head of his script in the suite.
# Goals of the script. All begin with gl-quit, by which the tests find the rules. `army`: 2 no soldier, warship or one
# in training; 1 few; 0 more, or a Wonder of his stands. `means`: 2 villagers, or his buildings feed one that trains his
# soldiers; 1 none, but food or stock for one; 0 nothing. `trainer`: 2 a building that trains; 1 none any more; 0 never
# had one. `on` says whether a clock runs, and holds its seconds after that. These four are worked out anew in each
# pass, but for what `trainer` remembers.
CLOCKS = {"soon": SOON, "late": LATE, "last": LATE}
NAMES = ("army", "means", "trainer", "on", *(f"{name}-since" for name in CLOCKS), "told")
NUMBERS = (87, 433, 472, 478, 198, 389, 493, 512)  # Goals that no other part of a script has.


def _must_take(original: Original, number: int) -> bool:
    """Say whether a goal of yours takes or brings a thing of his. What is only to destroy stays standing."""
    his = {thing.id for thing in original.players[number - 1].objects}
    goals = you(original).conditions
    return any(each.moved in his or (each.kind == "capture" and each.target in his) for each in goals)


# Some defeats of the person are declared as the victory of an enemy, and nobody knows whether that still ends the
# game once he resigned. So for each such defeat one of those whom it names stays.
NAMED = {
    "glory-of-greece-4": {2},
    **{"yamato-1": {2}, "yamato-2": {2}, "yamato-5": {2}, "yamato-7": {2}},
    "the-rise-of-rome-2": {2},
    **{"ave-caesar-1": {2}, "ave-caesar-2": {2}, "ave-caesar-4": {2}},
    "imperium-romanum-4": {2, 3, 4},
    **{"enemies-of-rome-1": {2, 3, 4}, "enemies-of-rome-3": {2}},
    "the-first-punic-war-1": {2},
}


def stays(original: Original, mission: str, number: int) -> str | None:
    """Say why an opponent never gives up, or None when he may."""
    if str(number) not in all_settings().get(mission, {}):
        return "no script of ours plays him: he only stands and guards"
    terms = tribute(mission)
    asks = [terms["player"], *terms["friends"]] if terms else []
    if you(original).stances[number - 1] != ENEMY or number in asks:
        return "he is not your enemy from the start"
    if (sent := reinforcements(mission)) and sent["player"] == number:
        return "new soldiers are sent to him"
    if number in NAMED.get(mission, ()):
        return "a defeat of yours is declared as his victory"
    if held := sorted({object_name(thing.kind) for thing in original.players[number - 1].objects} & HELD):
        return f"he holds: {', '.join(held)}"
    return "you must take or bring a thing of his" if _must_take(original, number) else None


def _buildings(name: str) -> list[int]:
    """Give every id of a building, in each age."""
    first = rome_id(name)
    return sorted({first, *later_forms(first), *switched((name,), "buildings")})


def _soldiers(settings: Settings) -> list[int]:
    """Give the ids of everybody whom he may train, the newer kinds of his army too."""
    names = set(settings.get("trains", {}))
    for step in settings.get("army", []):
        names |= set(step.get("instead", {})) | set(step.get("trains", {}))
    return sorted({form for name in names for form in (rome_id(name), *later_forms(rome_id(name)))})


def _goal(name: str) -> str:
    return f"gl-quit-{name}"


def _set(name: str, value: int) -> str:
    return f"set-goal {_goal(name)} {value}"


def _is(name: str, value: int) -> str:
    return f"goal {_goal(name)} {value}"


def _makers(settings: Settings) -> list[int]:
    """Give every id of the buildings that train what he trains."""
    names = set(settings.get("trains", {}))
    for step in settings.get("army", []):
        names |= set(step.get("instead", {})) | set(step.get("trains", {}))
    makers = {building for building, kinds in TRAINS_AT.items() if names & set(kinds)}
    makers |= {"Temple"} if "Priest" in names else set()
    return sorted({each for name in makers for each in _buildings(name)})


def _look(rules: Rules, settings: Settings, *, fed: bool) -> None:
    """Say in each pass what he still has. A later rule overrides an earlier one."""
    rules.rule(["true"], [_set("army", 2), _set("means", 0)])
    rules.rule([_is("trainer", 2)], [_set("trainer", 1)])  # He had one. The rules below say whether he has.
    counts = ("military-population", "warboat-count")
    for count in counts:
        rules.rule([f"{count} >= 1"], [_set("army", 1)])
    trained = _soldiers(settings)
    for kind in (*trained, rome_id("Priest")):  # Who is in training counts here already.
        rules.rule([f"unit-type-count-total {kind} >= 1"], [_set("army", 1)])
    for count in counts:
        rules.rule([f"{count} > {FEW}"], [_set("army", 0)])
    rules.rule([f"building-type-count-total {rome_id('Wonder')} >= 1"], [_set("army", 0)])
    for kind in trained:
        rules.rule([f"can-train {kind}"], [_set("means", 1)])
    for kind in _buildings("Town Center"):
        due = [f"building-type-count-total {kind} >= 1", f"food-amount >= {VILLAGER_PRICE}"]
        rules.rule(due, [_set("means", 1)])
    for kind in ("villager", rome_id("Fishing Boat")):
        rules.rule([f"unit-type-count-total {kind} >= 1"], [_set("means", 2)])
    # What his buildings bring may take minutes for a ship, so he is never held to have nothing while one can be built.
    for kind in _makers(settings) if fed else []:
        rules.rule([f"building-type-count-total {kind} >= 1"], [_set("means", 2)])
    for kind in sorted({each for name in TRAINERS for each in _buildings(name)}):
        rules.rule([f"building-type-count-total {kind} >= 1"], [_set("trainer", 2)])


def _whether(*, fed: bool) -> dict[str, list[list[str]]]:
    """Give when each clock runs. Whom his buildings feed is never held to have no stock for good."""
    beaten = [_is("trainer", 1), *([] if fed else [_is("means", 0)])]
    some = f"up-compare-goal {_goal('army')} >= 1"
    return {
        "soon": [[_is("army", 2), each] for each in beaten],
        "late": [[_is("army", 2), f"up-compare-goal {_goal('means')} < 2"]],
        "last": [[some, each] for each in beaten],
    }


def _leaves(rules: Rules, due: list[str], number: int) -> None:
    """Tell the triggers that he gives up, once, and note when."""
    told = _goal("told")
    rules.rule([*due, _is("told", 0)], [f"set-signal {SIGNAL + number}", f"up-get-fact game-time 0 {told}"])


def _clocks(rules: Rules, number: int, *, fed: bool) -> None:
    """Run the clocks one after the other, all with the same goal `on`."""
    on = _goal("on")
    for name, whether in _whether(fed=fed).items():
        since = _goal(f"{name}-since")
        rules.rule(["true"], [_set("on", 0)])
        for facts in whether:
            rules.rule(facts, [_set("on", 1)])
        rules.rule([_is("on", 0)], [f"set-goal {since} -1"])
        rules.rule([_is("on", 1), f"up-compare-goal {since} < 0"], [f"up-get-fact game-time 0 {since}"])
        rules.rule([_is("on", 1)], [f"up-get-fact game-time 0 {on}", f"up-modify-goal {on} g:- {since}"])
        due = [f"up-compare-goal {on} >= {CLOCKS[name]}", f"game-time >= {FIRST_MINUTES}"]
        _leaves(rules, due, number)


def _resigns(rules: Rules) -> None:
    """Resign a moment after the message."""
    on, told = _goal("on"), _goal("told")
    gone = f"up-compare-goal {told} > 0"
    rules.rule([gone], [f"up-get-fact game-time 0 {on}", f"up-modify-goal {on} g:- {told}"])
    rules.rule([gone, f"up-compare-goal {on} >= {TOLD}"], ["resign", "disable-self"])


def _goals(rules: Rules) -> None:
    for name, goal in zip(NAMES, NUMBERS, strict=True):
        rules.constant(_goal(name), goal)


def quits_after(seconds: int, number: int) -> str:
    """Return the script of one who gives up at a set time, with our own words and signal. The suite looks at him."""
    rules = Rules()
    _goals(rules)
    rules.rule(["true"], [_set("told", 0), "disable-self"])
    _leaves(rules, [f"game-time >= {seconds}"], number)
    _resigns(rules)
    return "\n".join([QUITS, *rules.lines])


def _without_villagers(rules: Rules, number: int) -> None:
    """Give up a minute after the last villager, although soldiers stand and his stock pays for another one.

    A minute after the last building that trains as well, so that nobody hunts a villager who hides.

    The clock is not set back: the one whom he may still train keeps him in no longer (the owner, 2026-12-30).
    """
    since, on = _goal("soon-since"), _goal("on")
    rules.rule(["true"], [f"set-goal {since} -1", _set("told", 0), "disable-self"])
    rules.rule(["true"], [_set("trainer", 0)])
    for kind in sorted({each for name in TRAINERS for each in _buildings(name)}):
        rules.rule([f"building-type-count-total {kind} >= 1"], [_set("trainer", 1)])
    for gone in ("unit-type-count-total villager < 1", _is("trainer", 0)):
        rules.rule([gone, f"up-compare-goal {since} < 0"], [f"up-get-fact game-time 0 {since}"])
    rules.rule(["true"], [f"up-get-fact game-time 0 {on}", f"up-modify-goal {on} g:- {since}"])
    due = [f"up-compare-goal {since} >= 0", f"up-compare-goal {on} >= {SOON}", f"game-time >= {FIRST_MINUTES}"]
    _leaves(rules, due, number)
    _resigns(rules)


def part(original: Original, mission: str, number: int, settings: Settings, *, fed: bool) -> str:
    """Return the rules with which he gives up, or nothing for one who never does.

    `fed` says that his buildings bring him resources (trickle.py).
    """
    if stays(original, mission, number) is not None:
        return ""
    rules = Rules()
    _goals(rules)
    if settings.get("town", {}).get("converted"):
        _without_villagers(rules, number)
        return "\n".join(rules.lines)
    start = [_set(f"{name}-since", -1) for name in CLOCKS]
    rules.rule(["true"], [*start, _set("trainer", 0), _set("told", 0), "disable-self"])
    _look(rules, settings, fed=fed)
    _clocks(rules, number, fed=fed)
    _resigns(rules)
    return "\n".join(rules.lines)


def told_as(called: str) -> str:
    """Give the message that says it of the player of this name."""
    name = called.replace("\u00a0", " ")
    who = name if name in CITIES else f"The {name}"
    return f"{who} gave up."


def announce(scenario: Scenario, person: int, number: int, name: str) -> None:
    """Say in the middle of the screen of `person` that the player of this number gives up."""
    heard = new_trigger(scenario, f"player {number} gives up: you are told")
    _ = heard.new_condition.ai_signal(ai_signal=SIGNAL + number)
    _ = heard.new_effect.display_instructions(
        source_player=person, display_time=SHOWN, instruction_panel_position=MIDDLE, message=name
    )


def tell(scenario: Scenario, original: Original, mission: str) -> None:
    """Say it of everybody who may give up."""
    for player in original.players[1:]:
        if stays(original, mission, player.number) is None:
            announce(scenario, you(original).number, player.number, told_as(player.name))
