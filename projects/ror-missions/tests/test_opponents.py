"""Reads the scripts of all opponents as the game would: known commands and names, and no rule that is too long."""

import re
from pathlib import Path
from typing import cast

import pytest

from ror_missions import opponents
from ror_missions.allowed import reached
from ror_missions.bowmen import with_bowmen
from ror_missions.comfort import Comfort
from ror_missions.cursor import UnreadableError
from ror_missions.economy import settle
from ror_missions.ending import end
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name
from ror_missions.names import object_name
from ror_missions.opponents import LEVELS, script_for
from ror_missions.originals import Object, Original
from ror_missions.our_scripts import NUMBERS, script
from ror_missions.settings import RESEARCHES, SHARES, Attack, Settings, all_settings, numbers, rome_id
from ror_missions.shores import WARSHIPS
from ror_missions.sources import MULTIPLY, WORK_RATE
from ror_missions.suite.greece import GREECE
from ror_missions.suite.maps import built, planned
from ror_missions.suite.orders import ORDERS
from ror_missions.suite.sea import FLEETS

RULES = Path(__file__).parents[1] / "rules"
LONGEST_RULE = 20  # Facts and actions. A very long rule gives an error, and nobody has measured where that begins.
# How many parameters each command has, from https://airef.github.io/commands/commands-details.html
FACTS = {
    **dict.fromkeys(("true", "town-under-attack"), 0),
    **dict.fromkeys(("can-build", "can-research", "can-train", "timer-triggered"), 1),
    **dict.fromkeys(("can-afford-unit", "unit-available"), 1),
    **dict.fromkeys(
        (
            "difficulty",
            "event-detected",
            "food-amount",
            "gold-amount",
            "wood-amount",
            "stone-amount",
            "game-time",
            "goal",
            "military-population",
            "warboat-count",
            "housing-headroom",
            "population-headroom",
        ),
        2,
    ),
    **dict.fromkeys(
        (
            "building-type-count",
            "building-type-count-total",
            "dropsite-min-distance",
            "up-compare-goal",
            "up-timer-status",
            "strategic-number",
            "unit-type-count-total",
        ),
        3,
    ),
    **dict.fromkeys(("up-group-size", "up-pending-objects", "up-research-status"), 4),
    "up-set-target-object": 3,
    "up-pending-placement": 2,
}
ACTIONS = {
    **dict.fromkeys(("disable-self", "resign", "up-full-reset-search"), 0),
    **dict.fromkeys(
        ("build", "disable-timer", "research", "set-signal", "train", "up-set-target-point", "up-get-search-state"), 1
    ),
    **dict.fromkeys(("acknowledge-event", "enable-timer", "set-goal", "set-strategic-number", "up-copy-point"), 2),
    **dict.fromkeys(("up-get-object-data", "up-get-point", "up-reset-group"), 2),
    **dict.fromkeys(
        ("up-clean-search", "up-get-point-distance", "up-set-group", "up-get-fact", "up-modify-group-flag"), 3
    ),
    **dict.fromkeys(("up-modify-goal", "up-set-target-object"), 3),
    **dict.fromkeys(("up-assign-builders", "up-build", "up-create-group", "up-filter-distance", "up-filter-status"), 4),
    **dict.fromkeys(("up-get-threat-data", "up-lerp-tiles", "up-remove-objects", "up-reset-search"), 4),
    **dict.fromkeys(("up-target-objects", "up-target-point", "up-find-local", "up-find-remote"), 4),
    "up-find-resource": 4,
    "up-chat-data-to-all": 3,
    "up-modify-group-flag": 3,
    "up-modify-sn": 3,
    "up-reset-placement": 2,
}
OURS = ("gl-", "guards", "wave", "siege-in", "seconds-", "hero", "slinger-class", "danger-", "landing")

type _Tree = list["str | _Tree"]
LEVEL = 19  # The condition Difficulty Level.


def _missions() -> dict[str, Original]:
    named = {short_name(mission): mission for mission in all_missions(KEPT)}
    return {name: load(named[name]) for name in all_settings()}


MISSIONS = _missions()
OPPONENTS = [(mission, int(number)) for mission, players in all_settings().items() for number in players]
each_opponent = pytest.mark.parametrize(("mission", "number"), OPPONENTS)


def _read(text: str) -> _Tree:
    found: _Tree = []
    levels = [found]
    marks = cast("list[str]", re.findall(r"[()]|[^\s()]+", re.sub(";.*", "", text)))
    for mark in marks:
        if mark == "(":
            levels[-1].append(inner := [])
            levels.append(inner)
        elif mark == ")":
            _ = levels.pop()
        else:
            levels[-1].append(mark)
    assert len(levels) == 1
    return found


def _wrong(command: "str | _Tree", known: dict[str, int], names: set[str]) -> list[str]:
    if isinstance(command, str):
        return [f"{command} stands alone"]
    name, *rest = command
    if name in {"or", "and", "not"}:
        return [line for each in rest for line in _wrong(each, known, names)]
    if known.get(str(name)) != len(rest):
        return [f"{command}"]
    return [f"{word} has no value" for word in rest if str(word).startswith(OURS) and word not in names]


@each_opponent
def test_the_script_has_no_mistake_that_can_be_seen(mission: str, number: int) -> None:
    has_no_mistake(script_for(MISSIONS[mission], mission, number))


def test_neither_have_those_of_the_suite() -> None:
    """The tests of its last map build scripts from the same parts."""
    texts = [
        str(player.ai_script)
        for tests in planned((*FLEETS, *ORDERS, *GREECE))
        for player in built(tests).scenario.player_manager.players[1:]
        if str(player.ai_script).startswith("; The general opponent")
    ]
    assert len(texts) == 10
    for text in texts:
        has_no_mistake(text)


def has_no_mistake(text: str) -> None:
    rules = _read(text)
    names = [str(rule[1]) for rule in rules if rule[0] == "defconst"]
    assert len(names) == len(set(names))
    seen: set[str] = set()
    for rule in rules:
        if rule[0] == "defconst":
            seen.add(str(rule[1]))
            continue
        middle = rule.index("=>")
        facts, actions = rule[1:middle], rule[middle + 1 :]
        assert facts
        assert actions
        assert len(facts) + len(actions) <= LONGEST_RULE
        assert [line for fact in facts for line in _wrong(fact, FACTS, seen)] == []
        assert [line for action in actions for line in _wrong(action, ACTIONS, seen)] == []


@each_opponent
def test_no_two_goals_share_a_number(mission: str, number: int) -> None:
    text = script_for(MISSIONS[mission], mission, number)
    goals = re.finditer(r"\(defconst (gl-\S+) (\d+)\)", text)
    numbers = [int(found[2]) for found in goals if not found[1].endswith("-y")]
    places = {int(found[2]) + 1 for found in re.finditer(r"\(defconst (gl-\S+-x) (\d+)\)", text)}
    assert len(numbers) == len(set(numbers))
    assert not places & set(numbers)


@each_opponent
def test_he_can_have_what_he_trains_and_builds(mission: str, number: int) -> None:
    """Neither his people nor the limits of the mission may stand in the way."""
    player, settings = MISSIONS[mission].players[number - 1], all_settings()[mission][str(number)]
    can = {name for kind in reached(player, player.switched_off).things for name in kind}
    can |= {"Clubman"}  # The tree of the original counts him from the first second.
    assert set(settings.get("trains", {})) - can == set()
    assert set(settings.get("town", {}).get("builds", {})) - can == set()


def _name(thing: Object) -> str:
    return object_name(thing.kind)


# Whom a wave on land takes. Priests, heroes and siege weapons beyond their number stay, and a Scout is of a class of
# its own (947), so he leaves only where the settings say so.
ON_LAND = frozenset(
    {
        *("Clubman", "Axeman", "Short Swordsman", "Broad Swordsman", "Long Swordsman", "Hoplite", "Phalanx", "Legion"),
        *("Centurion", "Slinger", "Bowman", "Improved Bowman", "Composite Bowman", "Chariot Archer", "Horse Archer"),
        *("Elephant Archer", "Heavy Horse Archer", "Chariot", "Scythe Chariot", "Cavalry", "Heavy Cavalry"),
        *("Cataphract", "War Elephant", "Armored Elephant", "Camel Rider"),
    }
)


def _leaves(name: str, attack: Attack) -> bool:
    """Say whether a wave really takes him. Ships go with ships."""
    if name.lower() in attack.get("stays", []):
        return False
    if attack.get("how") == "ships":
        return name in WARSHIPS
    return name in ON_LAND or (name == "Scout" and attack.get("takes_scouts", False))


@each_opponent
def test_he_trains_enough_for_his_largest_wave(mission: str, number: int) -> None:
    """Whoever trains nobody sends those who stand on the map, and no level gives him more."""
    settings = with_bowmen(all_settings()[mission][str(number)], MISSIONS[mission].players[number - 1])
    attack = settings.get("attack", {})
    if "size" not in attack or attack.get("how") == "skirmish":
        return
    places = [place for place, name in enumerate(settings.get("trains", {}), start=1) if _leaves(name, attack)]
    if not places:
        there = [thing for thing in MISSIONS[mission].players[number - 1].objects if _leaves(_name(thing), attack)]
        assert len(there) >= attack["size"][1] + settings.get("guards", 0)
        return
    text = script_for(MISSIONS[mission], mission, number)
    for fact in LEVELS.values():
        rule = text.partition(f"    ({fact})")[2].partition("(defrule")[0]
        values = {found[1]: int(found[2]) for found in re.finditer(r"set-goal (\S+) (\d+)", rule)}
        soldiers = sum(values[f"gl-wanted-{place}"] for place in places)
        # Whoever never leaves stands guard already.
        kept = sum(
            values[f"gl-wanted-{place}"]
            for place, name in enumerate(settings.get("trains", {}), start=1)
            if name.lower() in attack.get("stays", [])
        )
        guards = 0 if attack.get("how") == "ships" else settings.get("guards", 0)  # A guard takes no ship (waves.py).
        assert soldiers >= values["gl-largest"] + max(guards - kept, 0)


@each_opponent
def test_the_settings_are_those_of_the_rules(mission: str, number: int) -> None:
    """The minute of the first attack, or none."""
    slug, _, place = mission.rpartition("-")
    (path,) = (RULES / slug).glob(f"{place}-*.md")
    text = path.read_text(encoding="utf-8").partition("## 4.")[2]
    _, _, his = text.partition(f" ({number}), ")
    told = re.search(r"\*\*Settings\*\*[^\n]*first attack (none|minute (\d+))", his)
    assert told
    his = all_settings()[mission][str(number)]
    # Whoever only comes by ship has the minute of his first landing.
    first = his.get("attack", {}).get("first", his.get("landing", {}).get("first"))
    assert first == (int(told[2]) if told[2] else None)


def _values(text: str, goal: str) -> list[int]:
    return [int(found[1]) for found in re.finditer(rf"set-goal {goal} (\d+)", text)]


def test_each_level_changes_the_numbers_by_the_general_table() -> None:
    text = script_for(MISSIONS["reign-of-the-hittites-1"], "reign-of-the-hittites-1", 2)
    assert _values(text, "gl-first") == [18 * 60, 12 * 60, 9 * 60]
    assert _values(text, "gl-villagers-wanted") == [13, 20, 30]
    assert _values(text, "gl-largest") == [8, 12, 16]


def test_whoever_is_not_named_stands_still() -> None:
    assert script_for(MISSIONS["reign-of-the-hittites-2"], "no-mission", 3) == script("still")


def test_nobody_takes_what_is_nobody_s() -> None:
    for mission, number in OPPONENTS:
        text = script_for(MISSIONS[mission], mission, number)
        assert "(set-strategic-number sn-allow-capturing-gaia-units 0)" in text


def test_refuses_names_that_it_does_not_know(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(UnreadableError, match="names `Knight`"):
        _ = rome_id("Knight")
    mission = "reign-of-the-hittites-1"
    wrong = Settings(trains={"Clubman": 1}, attack={"first": 1, "size": [1, 1], "at": ["the moon"]})
    monkeypatch.setattr(opponents, "all_settings", lambda: {mission: {"2": wrong}})
    with pytest.raises(UnreadableError, match="target `the moon`"):
        _ = script_for(MISSIONS[mission], mission, 2)


def test_the_technologies_are_those_of_the_game() -> None:
    assert RESEARCHES["Iron Age"] == 103


def test_guards_are_soldiers_and_no_priests_ships_or_heroes() -> None:
    """The guards come off those whom a wave could take, and not off everybody with a weapon."""
    text = script_for(MISSIONS["reign-of-the-hittites-3"], "reign-of-the-hittites-3", 3)
    counted, _, _ = text.partition("(up-modify-goal gl-ready g:- gl-watch-lack)")
    assert "(set-goal gl-watch-lack 5)" in text
    search = counted.rpartition("(up-full-reset-search)")[2]
    assert "(up-find-local c: 906 c: 40)" in search
    assert "(up-remove-objects 1 1 == hero)" in search
    assert "gl-soldiers" not in search


def test_a_late_wave_leaves_with_whoever_is_there() -> None:
    for mission, number in OPPONENTS:
        if "attack" in all_settings()[mission][str(number)]:
            text = script_for(MISSIONS[mission], mission, number)
            assert "(up-modify-goal gl-wave-size g:= gl-ready)" in text


def test_the_gutians_wait_for_the_captives_and_yamhad_stays_out_of_their_land() -> None:
    mission = "reign-of-the-hittites-2"
    babylon, yamhad, gutians = (script_for(MISSIONS[mission], mission, number) for number in (3, 4, 5))
    home = "(up-copy-point gl-goal-x gl-home-x)"
    assert home in gutians
    assert home not in babylon
    assert "(up-set-target-point gl-avoid-x)" in yamhad
    assert "(up-set-target-point gl-avoid-x)" not in babylon
    leaves = [
        next(rule for rule in text.split("(defrule") if "up-create-group 0 0 c: wave" in rule)
        for text in (babylon, yamhad)
    ]
    assert "(goal gl-free 1)" in leaves[0]  # The last wave is over, or has had its time.
    assert "(goal gl-free 1)" not in leaves[1]  # His mounted archers are joined while they are out.


def test_the_first_research_holds_the_soldiers_back() -> None:
    text = script_for(MISSIONS["reign-of-the-hittites-1"], "reign-of-the-hittites-1", 2)
    assert "(set-goal gl-holding 1)" in text
    assert "(or (goal gl-holding 0) (town-under-attack))" in text


def test_babylon_stays_in_its_city_until_the_person_has_the_war_chest() -> None:
    mission = "reign-of-the-hittites-2"
    original = MISSIONS[mission]
    text = script_for(original, mission, 2)
    leaves = next(rule for rule in text.split("(defrule") if "up-create-group 0 0 c: wave" in rule)
    assert "(goal gl-called 1)" in leaves
    assert "(event-detected trigger 2)" in text
    assert "(set-goal gl-camp-x 140)" in text  # The place where the person has to bring it.
    scenario, numbers = laid_out(original, mission)
    _ = end(scenario, original, numbers, mission, Comfort())
    (told,) = (each for each in scenario.trigger_manager.triggers if each.name.startswith("Babylon (2) hears"))
    assert [each.ai_script_goal for each in told.effects] == [2]
    (chest,) = (each for each in original.players[1].objects if object_name(each.kind) == "War Chest")
    assert [(each.unit_object, each.source_player) for each in told.conditions] == [(numbers[chest.id], 1)]


def test_the_sources_of_a_town_give_half_as_much_again_at_a_smaller_income() -> None:
    mission = "reign-of-the-hittites-2"
    scenario, numbers = laid_out(MISSIONS[mission], mission)
    _ = end(scenario, MISSIONS[mission], numbers, mission, Comfort())
    changes = [each for each in scenario.trigger_manager.triggers if each.name.endswith("sources last longer")]
    assert [each.name.partition(" (")[2][0] for each in changes] == ["3", "4", "5"]  # The guards of 2 gather nothing.
    more, slower = 1.0, 1.0
    for effect in changes[0].effects:
        assert effect.source_player == 3
        factor = float(effect.quantity) if effect.operation == MULTIPLY else 1 / effect.quantity
        if effect.tribute_list == 189:
            more *= factor
        if effect.object_list_unit_id == 123:
            assert effect.object_attributes == WORK_RATE
            slower *= factor
    assert more == pytest.approx(1.5)
    assert more * slower == pytest.approx(0.9)


def test_on_hard_the_sources_last_half_as_long_again_at_the_same_income() -> None:
    """The owner, 2026-12-27: "make then enemies resources last 50% longer? We should decrease the rate"."""
    mission = "reign-of-the-hittites-2"
    scenario, numbers = laid_out(MISSIONS[mission], mission)
    _ = end(scenario, MISSIONS[mission], numbers, mission, Comfort())
    hard = [each for each in scenario.trigger_manager.triggers if each.name.endswith("even longer on Hard")]
    assert len(hard) == 3
    for each in hard:  # A trigger sees the level itself: not Easiest (4), not Standard (3) and not Moderate (2).
        asked = [(one.quantity, one.inverted) for one in each.conditions if one.condition_type == LEVEL]
        assert asked == [(4, 1), (3, 1), (2, 1)]
    more, slower = 1.0, 1.0
    for effect in hard[0].effects:
        factor = float(effect.quantity) if effect.operation == MULTIPLY else 1 / effect.quantity
        more *= factor if effect.tribute_list == 189 else 1
        slower *= factor if effect.object_list_unit_id == 123 else 1
    assert more == pytest.approx(1.5)
    assert more * slower == pytest.approx(1)


def test_babylon_stays_with_its_war_chest_when_it_is_back() -> None:
    text = script_for(MISSIONS["reign-of-the-hittites-2"], "reign-of-the-hittites-2", 2)
    rules = [rule for rule in text.split("(defrule") if rule]
    back = next(place for place, rule in enumerate(rules) if "(set-goal gl-called 0)" in rule)
    leaves = next(place for place, rule in enumerate(rules) if "up-create-group 0 0 c: wave" in rule)
    assert "(up-compare-goal gl-found > 0)" in rules[back]
    assert back < leaves
    (stays,) = (rule for rule in rules if "(up-copy-point gl-goal-x gl-kept-x)" in rule)
    assert "(goal gl-called 0)" in stays
    assert text.count("(set-goal gl-told 0)") == 1  # A second theft counts too.


def test_no_command_holds_a_name_that_the_game_may_not_know() -> None:
    """Return of Rome refused `object-data-distance`, and then the whole script did not run."""
    texts = [script(name) for name in ("breaker", "harasser", "town", "workers")]
    texts += [
        script_for(MISSIONS["reign-of-the-hittites-2"], "reign-of-the-hittites-2", number) for number in range(2, 6)
    ]
    unknown = ("object-data", "status-", "search-", "position-")
    for text in texts:
        commands = cast("list[str]", re.findall(r"\(up-([^()]+)\)", text))
        words = {word for command in commands for word in command.split()[1:]}
        assert not words & NUMBERS.keys()
        assert not {word for word in words if word.startswith(unknown)}


def test_nobody_waits_for_more_villagers_than_he_wants() -> None:
    """The Danaans of Claiming Territory wanted 5 on Standard and trained from 6 on, so only when attacked."""
    for mission, number in OPPONENTS:
        his = all_settings()[mission][str(number)]
        if "town" in his and "trains" in his:
            his = settle(MISSIONS[mission].players[number - 1], his)  # He may want more than the sheet says.
            text = script_for(MISSIONS[mission], mission, number)
            waits = {int(each[1]) for each in re.finditer(r"gl-villagers >= (\d+)\) \(town-under-attack\)", text)}
            # Whoever his buildings feed waits for none (the Gutians, #4319).
            assert max(waits, default=0) <= numbers("standard", his)["gl-villagers-wanted"], (mission, number)


def test_a_poor_opponent_sends_fewer_on_the_lowest_level_too() -> None:
    """With a first wave of 9 and 6 on Standard, four or five free soldiers would wait for ever."""
    his = all_settings()["glory-of-greece-8"]["4"]
    found = {level: numbers(level, his) for level in SHARES}
    assert {level: (each["gl-wave-size"], each["gl-smallest"]) for level, each in found.items()} == {
        "standard": (6, 4),
        "moderate": (9, 6),
        "hard": (12, 6),
    }
