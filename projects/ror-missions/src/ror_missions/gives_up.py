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
from ror_missions.settings import Settings, all_settings, rome_id
from ror_missions.signals import CITIES, PEOPLES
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
# Goals of the script. All begin with gl-quit, by which the tests find the rules.
GOALS = ("none", "few", "hands", "can", "pay", "trains", "had", "wonder", "soon", "late", "last")
CLOCKS = ("soon", "late", "last")
# Goals that no other part of a script has.
NUMBERS = (87, 433, 472, 478, 179, 198, 127, 128, 96, 99, 100, 103, 124, 185, 389, 493, 512)


def _must_take(original: Original, number: int) -> bool:
    """Say whether a goal of yours takes or brings a thing of his. What is only to destroy stays standing."""
    his = {thing.id for thing in original.players[number - 1].objects}
    goals = you(original).conditions
    return any(each.moved in his or (each.kind == "capture" and each.target in his) for each in goals)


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


def _look(rules: Rules, settings: Settings) -> None:
    """Say in each pass what he still has."""
    rules.rule(
        ["true"],
        [
            *(f"set-goal {_goal(name)} 1" for name in ("none", "few")),
            *(f"set-goal {_goal(name)} 0" for name in GOALS[2:] if name != "had"),
        ],
    )
    for count in ("military-population", "warboat-count"):
        rules.rule([f"{count} >= 1"], [f"set-goal {_goal('none')} 0"])
        rules.rule([f"{count} > {FEW}"], [f"set-goal {_goal('few')} 0"])
    trained = _soldiers(settings)
    for kind in (*trained, rome_id("Priest")):  # Who is in training counts here already.
        rules.rule([f"unit-type-count-total {kind} >= 1"], [f"set-goal {_goal('none')} 0"])
    for kind in trained:
        rules.rule([f"can-train {kind}"], [f"set-goal {_goal('can')} 1"])
    for kind in ("villager", rome_id("Fishing Boat")):
        rules.rule([f"unit-type-count-total {kind} >= 1"], [f"set-goal {_goal('hands')} 1"])
    for kind in _buildings("Town Center"):
        due = [f"building-type-count-total {kind} >= 1", f"food-amount >= {VILLAGER_PRICE}"]
        rules.rule(due, [f"set-goal {_goal('pay')} 1"])
    for kind in sorted({each for name in TRAINERS for each in _buildings(name)}):
        has = [f"set-goal {_goal(name)} 1" for name in ("trains", "had")]
        rules.rule([f"building-type-count-total {kind} >= 1"], has)
    rules.rule([f"building-type-count-total {rome_id('Wonder')} >= 1"], [f"set-goal {_goal('wonder')} 1"])


def _judge(rules: Rules, *, fed: bool) -> None:
    """Say which of the three clocks runs. Whom his buildings feed is never held to have no stock for good."""
    bare = [f"goal {_goal('had')} 1", f"goal {_goal('trains')} 0"]
    penniless = [f"goal {_goal(name)} 0" for name in ("hands", "pay", "can")]
    for why in [bare, *([] if fed else [penniless])]:
        rules.rule([f"goal {_goal('none')} 1", *why], [f"set-goal {_goal('soon')} 1"])
        rules.rule([f"goal {_goal('few')} 1", *why], [f"set-goal {_goal('last')} 1"])
    rules.rule([f"goal {_goal('none')} 1", f"goal {_goal('hands')} 0"], [f"set-goal {_goal('late')} 1"])
    rules.rule([f"goal {_goal('wonder')} 1"], [f"set-goal {_goal(name)} 0" for name in CLOCKS])


def _clocks(rules: Rules) -> None:
    for name, seconds in zip(CLOCKS, (SOON, LATE, LATE), strict=True):
        since = _goal(f"{name}-since")
        rules.rule([f"goal {_goal(name)} 0"], [f"set-goal {since} -1"])
        rules.rule([f"goal {_goal(name)} 1", f"up-compare-goal {since} < 0"], [f"up-get-fact game-time 0 {since}"])
        ran = [f"up-get-fact game-time 0 {_goal('for')}", f"up-modify-goal {_goal('for')} g:- {since}"]
        rules.rule([f"goal {_goal(name)} 1"], ran)
        due = [f"goal {_goal(name)} 1", f"up-compare-goal {_goal('for')} >= {seconds}", f"game-time >= {FIRST_MINUTES}"]
        rules.rule(due, [f"set-goal {_goal('go')} 1"])


def _leave(rules: Rules, number: int) -> None:
    """Tell the triggers that he gives up, and resign a moment later."""
    go, told, since = _goal("go"), _goal("told"), _goal("soon-since")
    rules.rule(
        [f"goal {go} 1", f"goal {told} 0"],
        [f"set-signal {SIGNAL + number}", f"up-get-fact game-time 0 {told}", "disable-self"],
    )
    ran = [f"up-get-fact game-time 0 {since}", f"up-modify-goal {since} g:- {told}"]
    rules.rule([f"up-compare-goal {told} > 0"], ran)
    rules.rule([f"up-compare-goal {told} > 0", f"up-compare-goal {since} >= {TOLD}"], ["resign", "disable-self"])


def _goals(rules: Rules) -> None:
    names = (*GOALS, *(f"{name}-since" for name in CLOCKS), "for", "go", "told")
    for name, goal in zip(names, NUMBERS, strict=True):
        rules.constant(_goal(name), goal)


def quits_after(seconds: int, number: int) -> str:
    """Return the script of one who gives up at a set time, with our own words and signal. The suite looks at him."""
    rules = Rules()
    _goals(rules)
    rules.rule(["true"], [f"set-goal {_goal('go')} 0", f"set-goal {_goal('told')} 0", "disable-self"])
    rules.rule([f"game-time >= {seconds}"], [f"set-goal {_goal('go')} 1", "disable-self"])
    _leave(rules, number)
    return "\n".join([QUITS, *rules.lines])


def part(original: Original, mission: str, number: int, settings: Settings, *, fed: bool) -> str:
    """Return the rules with which he gives up, or nothing for one who never does.

    `fed` says that his buildings bring him resources (trickle.py).
    """
    if stays(original, mission, number) is not None:
        return ""
    rules = Rules()
    _goals(rules)
    start = [f"set-goal {_goal(f'{name}-since')} -1" for name in CLOCKS]
    rules.rule(
        ["true"], [*start, *(f"set-goal {_goal(name)} 0" for name in ("had", "for", "go", "told")), "disable-self"]
    )
    _look(rules, settings)
    _judge(rules, fed=fed)
    _clocks(rules)
    _leave(rules, number)
    return "\n".join(rules.lines)


def told_as(called: str) -> str:
    """Give the message that says it of the player of this name."""
    name = called.replace("\u00a0", " ")
    who = name if name in CITIES else f"The {name}"
    return f"{who} {'give' if name in PEOPLES else 'gives'} up."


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
