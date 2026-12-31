"""An opponent of ours who is beaten gives up, so that nobody has to hunt his last house.

The owner, 2026-12-29: "no production buildings should also cause a resign. What happens now is it has a full complete
town, but no units, no resources, no villagers and it stays in until you defeat every house." And 2026-12-30: "It
should only stay in the game if it has a active economy, has the ability to get back a economy, or has resources left to
field an army." and "If the army gets small to the point where they can't produce more they should do a final hail mary
attack and if it fails resign." The rule in words is in rules/README.md. Who gives up counts as defeated (F-0053), so it
wins no mission that a defeat does not win.
"""

import re

from ror_missions.changes import reinforcements, tribute
from ror_missions.conversion import switched
from ror_missions.goals import ENEMY, you
from ror_missions.joined import MIDDLE, SHOWN
from ror_missions.limits import later_forms
from ror_missions.names import object_name
from ror_missions.originals import Original
from ror_missions.our_scripts import Rules, in_numbers
from ror_missions.production import TRAINS_AT
from ror_missions.settings import Settings, all_settings, rome_id
from ror_missions.signals import CITIES
from ror_missions.waves import LEAVERS, LONGEST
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
# had one. `gone`, only for who had an economy: 0 he has one or can get it or a soldier back; above that the passes
# since he cannot; LAST or BLOCKED while his last attack is on. During it the clocks rest, and `late-since` is when
# something last changed, `last-since` when it left, and `soon-since` what it saw last when it had met somebody (-1
# before). `army` and `means` are worked out anew in each pass, and hold that sight during the attack. So is `ON`,
# which says whether a clock runs and holds its seconds after that; it is the goal of a search, which nobody keeps.
CLOCKS = {"soon": SOON, "late": LATE, "last": LATE}
NAMES = ("army", "means", "trainer", "gone", *(f"{name}-since" for name in CLOCKS), "told")
NUMBERS = (87, 433, 472, 478, 198, 389, 493, 512)  # Goals that no other part of a script has.
GONE_GOAL = NUMBERS[NAMES.index("gone")]
ON = "gl-found"
LOOKS = 2  # So many passes in a row make sure that he cannot go on.
# The last attack of one who has nothing left, and of one whose villager does not come: that one stays blocked until a
# villager is there, whatever food he has.
LAST, BLOCKED = -2, -3
SENT = -1  # In `told`: the last attack was made.
FEWEST = 3  # For fewer soldiers no last attack is made: nobody waits for one man.
# Seconds. Without ever having met a foe the last attack ends after STUCK without a step, and UNFOUGHT after it left.
# Who has met one ends after QUIET without any change, and everybody ends HARD_END after he left.
STUCK, UNFOUGHT, QUIET, HARD_END = 60, 300, 120, 600
NEAR = 10  # Tiles from the first man of the last attack within which a foe or a building means that it fights.
# Neither is a soldier. A Fishing Boat still gathers while a Dock stands (the owner, 2026-12-31), and a count of its
# number holds the Fishing Ship too (F-0048). Whoever could build a Dock has a villager, who keeps him anyway.
TRADERS = ("Fishing Boat", "Trade Boat")
NOT_SOLDIERS = frozenset({"Light Transport", *TRADERS})
LATER_TRADERS = ("Fishing Ship", "Merchant Ship")  # What they become by an upgrade.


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


def every_building(name: str) -> list[int]:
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


def _names(settings: Settings) -> list[str]:
    names = set(settings.get("trains", {}))
    for step in settings.get("army", []):
        names |= set(step.get("instead", {})) | set(step.get("trains", {}))
    return sorted(names)


def _maker(name: str) -> str | None:
    return "Temple" if name == "Priest" else next((each for each, kinds in TRAINS_AT.items() if name in kinds), None)


def _makers(settings: Settings) -> list[int]:
    """Give every id of the buildings that train what he trains."""
    makers = {_maker(name) for name in _names(settings)}
    return sorted({each for name in makers if name for each in every_building(name)})


def _traders() -> set[int]:
    return {form for name in TRADERS for form in (rome_id(name), *later_forms(rome_id(name)))}


def has_trading_ships(original: Original, mission: str, number: int) -> bool:
    """Say whether an opponent has fishing or trade ships at the start, or trains them."""
    if set(all_settings().get(mission, {}).get(str(number), {}).get("trains", {})) & set(TRADERS):
        return True
    names = {*TRADERS, *LATER_TRADERS}
    return any(object_name(each.kind) in names for each in original.players[number - 1].objects)


def _with_a_dock(rules: Rules, facts: list[str], action: str) -> None:
    for dock in every_building("Dock"):
        rules.rule([*facts, f"building-type-count-total {dock} >= 1"], [action])


def _look(rules: Rules, settings: Settings, *, fed: bool, fishes: bool) -> None:
    """Say in each pass what he still has. A later rule overrides an earlier one."""
    rules.rule(["true"], [_set("army", 2), _set("means", 0)])
    rules.rule([_is("trainer", 2)], [_set("trainer", 1)])  # He had one. The rules below say whether he has.
    counts = ("military-population", "warboat-count")
    for count in counts:
        rules.rule([f"{count} >= 1"], [_set("army", 1)])
    trained = _soldiers(settings)
    for kind in (*trained, rome_id("Priest")):  # Who is in training counts here already.
        counted = [f"unit-type-count-total {kind} >= 1"]
        if kind in _traders():
            _with_a_dock(rules, counted, _set("army", 1))
        else:
            rules.rule(counted, [_set("army", 1)])
    for count in counts:
        rules.rule([f"{count} > {FEW}"], [_set("army", 0)])
    rules.rule([f"building-type-count-total {rome_id('Wonder')} >= 1"], [_set("army", 0)])
    for kind in trained:
        rules.rule([f"can-train {kind}"], [_set("means", 1)])
    for kind in every_building("Town Center"):
        due = [f"building-type-count-total {kind} >= 1", f"food-amount >= {VILLAGER_PRICE}"]
        rules.rule(due, [_set("means", 1)])
    rules.rule(["unit-type-count-total villager >= 1"], [_set("means", 2)])
    boat = [f"unit-type-count-total {rome_id('Fishing Boat')} >= 1"]
    if fishes:
        _with_a_dock(rules, boat, _set("means", 2))
    else:  # He has none to lose his Dock with, so his script stays as it is, also where you approved it.
        rules.rule(boat, [_set("means", 2)])
    # What his buildings bring may take minutes for a ship, so he is never held to have nothing while one can be built.
    for kind in _makers(settings) if fed else []:
        rules.rule([f"building-type-count-total {kind} >= 1"], [_set("means", 2)])
    for kind in sorted({each for name in TRAINERS for each in every_building(name)}):
        rules.rule([f"building-type-count-total {kind} >= 1"], [_set("trainer", 2)])


def _whether(*, fed: bool, economy: bool) -> dict[str, list[list[str]]]:
    """Give when each clock runs. Whom his buildings feed is never held to have no stock for good.

    Who had an economy and can pay for no soldier is seen to by `_economy`, and only his `late` clock waits for the
    villager whom he can still pay for.
    """
    beaten = [_is("trainer", 1), *([] if fed or economy else [_is("means", 0)])]
    some = f"up-compare-goal {_goal('army')} >= 1"
    short = f"up-compare-goal {_goal('means')} < 2"
    late = [_is("gone", 0), short, f"food-amount >= {VILLAGER_PRICE}"] if economy else [_is("army", 2), short]
    found = {
        "soon": [[_is("army", 2), each] for each in beaten],
        "late": [late],
        "last": [[some, each] for each in beaten],
    }
    on = f"up-compare-goal {_goal('gone')} >= -1"  # Nothing but the attack itself ends the last attack.
    return {name: [[*facts, on] for facts in each] for name, each in found.items()} if economy else found


def _leaves(rules: Rules, due: list[str], number: int) -> None:
    """Tell the triggers that he gives up, once, and note when."""
    told = _goal("told")
    rules.rule(
        [*due, f"up-compare-goal {told} <= 0"], [f"set-signal {SIGNAL + number}", f"up-get-fact game-time 0 {told}"]
    )


def _clocks(rules: Rules, settings: Settings, number: int, *, fed: bool, economy: bool) -> None:
    """Run the clocks one after the other, all with the same goal `ON`."""
    for name, whether in _whether(fed=fed, economy=economy).items():
        since = _goal(f"{name}-since")
        rules.rule(["true"], [f"set-goal {ON} 0"])
        for facts in whether:
            rules.rule(facts, [f"set-goal {ON} 1"])
        keeps = [f"up-compare-goal {_goal('gone')} >= -1"] if economy else []
        rules.rule([f"goal {ON} 0", *keeps], [f"set-goal {since} -1"])
        rules.rule([f"goal {ON} 1", f"up-compare-goal {since} < 0"], [f"up-get-fact game-time 0 {since}"])
        running = [f"goal {ON} 1"]
        rules.rule(running, [f"up-get-fact game-time 0 {ON}", f"up-modify-goal {ON} g:- {since}"])
        # `ON` is 1 or seconds here, and no clock is due after one second.
        due = [f"up-compare-goal {ON} >= {CLOCKS[name]}", f"game-time >= {FIRST_MINUTES}"]
        if name == "late" and economy:
            due.append(f"building-type-count-total {rome_id('Wonder')} < 1")
        if name == "late" and economy and _attacks(settings):
            # No villager comes: he cannot come back, so those who are left attack once like all others.
            _last_attack(rules, settings, number, due, BLOCKED)
        else:
            _leaves(rules, due, number)


def _elapsed(rules: Rules, facts: list[str], since: str) -> None:
    rules.rule(facts, [f"up-get-fact game-time 0 {ON}", f"up-modify-goal {ON} g:- {_goal(since)}"])


def _affords(rules: Rules, settings: Settings) -> None:
    """Set `ON` when he has a building of his and the price of a soldier that it trains.

    `can-train` alone would say no while the building is busy.
    """
    for name in _names(settings):
        if name in NOT_SOLDIERS or not (maker := _maker(name)):
            continue
        for form in sorted({rome_id(name), *later_forms(rome_id(name))}):
            for building in every_building(maker):
                facts = [f"building-type-count-total {building} >= 1", f"unit-available {form}"]
                facts += [f"can-afford-unit {form}", "housing-headroom > 0"]
                rules.rule(facts, [f"set-goal {ON} 1"])


def _economy(rules: Rules, settings: Settings) -> None:
    """Count in `gone` the passes in which he has no villager and can get neither one nor a soldier."""
    gone, means = _goal("gone"), _goal("means")
    rules.rule([f"up-compare-goal {gone} >= 0"], [f"up-modify-goal {gone} c:+ 1"])
    rules.rule([f"goal {means} 2"], [_set("gone", 0)])  # Also calls off the last attack.
    rules.rule(["true"], [f"set-goal {ON} 0"])
    rules.rule([f"food-amount >= {VILLAGER_PRICE}"], [f"set-goal {ON} 1"])
    _affords(rules, settings)
    for center in every_building("Town Center"):
        facts = [f"goal {ON} 1", f"building-type-count-total {center} >= 1"]
        rules.rule([*facts, f"up-compare-goal {gone} != {BLOCKED}"], [_set("gone", 0)])


def _attacks(settings: Settings) -> bool:
    """Say whether he has waves of his own to make a last one of. Who guards a thing or waits for a war makes none."""
    attack = settings.get("attack")
    return attack is not None and "follows" not in attack and attack.get("after") != "war"


def _by_sea(settings: Settings) -> bool:
    return settings.get("attack", {}).get("how") == "ships"


def _counted(settings: Settings) -> str:
    """Name the count of those who can make his last attack."""
    return "warboat-count" if _by_sea(settings) else "military-population"


def _send(rules: Rules, settings: Settings, due: list[str], state: int) -> None:
    """Send everybody who can fight, once. From here on it is a wave like any other: general/wave.per orders it."""
    kinds = ("warship-class",) if _by_sea(settings) else (*LEAVERS[""], "siege-weapon-class")
    send = [_set("gone", state), _set("soon-since", -1)]
    send += [f"up-get-fact game-time 0 {_goal(f'{name}-since')}" for name in ("late", "last")]
    send += ["up-full-reset-search", *(f"up-find-local c: {kind} c: 240" for kind in kinds)]
    send += ["up-remove-objects search-local object-data-type == hero"]
    send += ["up-reset-group c: guard"] if settings.get("guards") else []
    send += ["up-create-group 0 0 c: wave", "set-goal gl-left 2"]
    rules.rule([*due, f"{_counted(settings)} >= {FEWEST}", _is("told", 0)], send)
    rules.rule([_is("gone", state), _is("told", 0)], [_set("told", SENT)])  # The rule above is as long as one may be.


def _last_attack(rules: Rules, settings: Settings, number: int, due: list[str], state: int) -> None:
    """Send those who are left, once. With too few, or when they were sent before, he goes at once."""
    _leaves(rules, [*due, _is("told", SENT)], number)  # A villager came and died: once is once.
    _leaves(rules, [*due, f"{_counted(settings)} < {FEWEST}"], number)
    _send(rules, settings, due, state)


def _sees(rules: Rules, stand: str) -> None:
    """Note when something last changed in the last attack: a step of its first man, or what it sees near him.

    Seen are the foes and buildings near him, up to five of a kind, and how many soldiers he still has.
    """
    army, means, seen, now = _goal("army"), _goal("means"), _goal("soon-since"), _goal("late-since")
    foes = ("building-class", "villager-class", *LEAVERS[""], "warship-class")
    look = ["up-full-reset-search", "up-set-target-point gl-own-x", f"up-filter-distance c: -1 c: {NEAR}"]
    look += [f"up-find-remote c: {kind} c: 5" for kind in foes]
    rules.rule([stand], [*look, f"up-get-search-state {ON}"])
    rules.rule([stand, "up-compare-goal gl-moved >= 2"], [f"up-get-fact game-time 0 {now}"])
    near = [stand, f"up-compare-goal {ON}-others > 0"]
    sight = [f"up-modify-goal {army} g:= {ON}-others", f"up-modify-goal {army} c:* 256"]
    sight += [f"up-get-fact military-population 0 {means}", f"up-modify-goal {army} g:+ {means}"]
    rules.rule(near, sight)
    rules.rule([*near, f"up-compare-goal {army} g:!= {seen}"], [f"up-get-fact game-time 0 {now}"])
    rules.rule(near, [f"up-modify-goal {seen} g:= {army}"])


def _leaves_beaten(rules: Rules, settings: Settings, number: int) -> None:
    """Make him go who cannot go on: at once, or after one last attack with all his soldiers."""
    gone = _goal("gone")
    wonder = f"building-type-count-total {rome_id('Wonder')} < 1"
    due = [f"up-compare-goal {gone} >= {LOOKS}", wonder, f"game-time >= {FIRST_MINUTES}"]
    if not _attacks(settings):
        _leaves(rules, due, number)
        return
    stand = f"up-compare-goal {gone} <= {LAST}"
    held = [stand, wonder]  # A Wonder keeps him here as everywhere.
    unmet = f"up-compare-goal {_goal('soon-since')} < 0"
    # What ends the last attack stands before what starts it: the game counts a new group only a pass later.
    _sees(rules, stand)
    # No wave is picked while it is on: every pick of a wave waits for its time.
    later = ["up-modify-goal gl-next-wave g:= gl-time", "up-modify-goal gl-next-wave g:+ gl-pause"]
    rules.rule([stand], later)
    for since, unmet_after, after in (("late-since", STUCK, QUIET), ("last-since", UNFOUGHT, HARD_END)):
        _elapsed(rules, [stand], since)
        _leaves(rules, [*held, unmet, f"up-compare-goal {ON} >= {unmet_after}"], number)
        _leaves(rules, [*held, f"up-compare-goal {ON} >= {after}"], number)
    _leaves(rules, [*held, f"up-group-size c: wave < {FEWEST}"], number)
    _last_attack(rules, settings, number, due, LAST)


def _new_wave(parts: list[str]) -> list[str]:
    """Give what a script forgets when a wave has just left: a stuck count, a breach, that it found nobody."""
    found: dict[str, None] = {}
    for part in parts:
        facts, _, actions = re.sub(r";.*", "", part).partition("\n)")[0].partition("=>")
        if facts.strip() in {"(goal gl-left 1)", "(goal gl-left 2)"} and "set-goal gl-left" not in actions:
            found |= dict.fromkeys(re.findall(r"^\s*\((.*)\)\s*$", actions, re.MULTILINE))
    return list(found)


def around_the_last_attack(text: str) -> str:
    """Make the last attack start as a new wave, and every other pick wait while it is on.

    Its rules stand behind the general script, where the 2 of a new wave is a 1 before anybody reads it. So what a new
    wave forgets is done again where the last attack is sent. A group made anew would take its soldiers, or leave them
    without orders. Rules that share their facts with one that makes a group go together with it.
    """
    if f"set-goal {_goal('gone')} {LAST}" not in text:
        return text
    head, *parts = text.split("(defrule")
    facts = [part.partition("=>")[0] for part in parts]
    taking = re.compile(r"\((?:up-create-group|up-reset-group|up-modify-group-flag|attack-now)\b")
    pairs = zip(facts, parts, strict=True)
    held = {each for each, part in pairs if "gl-quit" not in part and taking.search(part)}
    # A wave waits of itself: the last attack holds back the time of the next one.
    held = {each for each in held if "g:>= gl-next-wave)" not in each} - {"\n    (true)\n"}
    fact = f"\n    (up-compare-goal {GONE_GOAL} >= -1)"
    anew = _new_wave(parts)
    done: list[str] = []
    for each, part in zip(facts, parts, strict=True):
        if f"(set-goal {_goal('told')} {SENT})" in part and anew:
            room = LONGEST - each.count("\n    (")
            for start in range(0, len(anew), room):
                actions = "".join(f"    ({action})\n" for action in anew[start : start + room])
                done.append(f"{each}=>\n{actions})\n\n")
        done.append(f"{fact}{part}" if each in held else part)
    return "(defrule".join([head, *done])


def _resigns(rules: Rules) -> None:
    """Resign a moment after the message."""
    on, told = ON, _goal("told")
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
    rules.constant(ON, 91)
    rules.rule(["true"], [_set("told", 0), "disable-self"])
    _leaves(rules, [f"game-time >= {seconds}"], number)
    _resigns(rules)
    return "\n".join([QUITS, *rules.lines])


def _without_villagers(rules: Rules, number: int) -> None:
    """Give up a minute after the last villager, although soldiers stand and his stock pays for another one.

    A minute after the last building that trains as well, so that nobody hunts a villager who hides.

    The clock is not set back: the one whom he may still train keeps him in no longer (the owner, 2026-12-30).
    """
    since, on = _goal("soon-since"), ON
    rules.rule(["true"], [f"set-goal {since} -1", _set("told", 0), "disable-self"])
    rules.rule(["true"], [_set("trainer", 0)])
    for kind in sorted({each for name in TRAINERS for each in every_building(name)}):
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
    economy = fed or "town" in settings  # Whom the mission only stands there never had one.
    fishes = has_trading_ships(original, mission, number)
    return rules_for(settings, number, fed=fed, economy=economy, fishes=fishes)


def rules_for(settings: Settings, number: int, *, fed: bool, economy: bool, fishes: bool = False) -> str:
    """Return the rules with which one who may give up does so. A map of the suite has no mission to ask."""
    rules = Rules()
    _goals(rules)
    if settings.get("town", {}).get("converted"):
        _without_villagers(rules, number)
        return "\n".join(rules.lines)
    start = [_set(f"{name}-since", -1) for name in CLOCKS]
    start += [_set("trainer", 0), _set("gone", 0 if economy else -1), _set("told", 0)]
    rules.rule(["true"], [*start, "disable-self"])
    _look(rules, settings, fed=fed, fishes=fishes)
    if economy:
        _economy(rules, settings)
        _leaves_beaten(rules, settings, number)
    _clocks(rules, settings, number, fed=fed, economy=economy)
    _resigns(rules)
    return in_numbers("\n".join(rules.lines))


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
