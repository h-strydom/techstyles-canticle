"""When an opponent of ours gives up.

The owner, 2026-12-29: "What happens now is it has a full complete town, but no units, no resources, no villagers and
it stays in until you defeat every house." The rules of a script run here on a model of what he has.
"""

import operator
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import cache
from typing import cast

import pytest
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import rules
from rule_facts import COMPARE, of_goals
from test_opponents import has_no_mistake

from ror_missions import layout
from ror_missions.camps import BUILDINGS
from ror_missions.comfort import switched_on
from ror_missions.gives_up import (
    GONE_GOAL,
    HELD,
    LAST,
    SIGNAL,
    around_the_last_attack,
    has_trading_ships,
    stays,
    told_as,
)
from ror_missions.goals import you
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.originals import Original
from ror_missions.settings import SHARES, all_settings, rome_id
from ror_missions.shores import over_water
from ror_missions.signals import CITIES
from ror_missions.suite import beaten
from ror_missions.suite.goods import GOODS
from ror_missions.suite.maps import built
from ror_missions.trickle import SHIPS, gift
from scenarios.library import blank

MISSIONS: dict[str, Original] = {
    short_name(mission): wanted(load(mission), short_name(mission), switched_on()) for mission in all_missions(KEPT)
}
OPPONENTS = [(mission, player.number) for mission, original in MISSIONS.items() for player in original.players[1:]]
QUITTERS = [each for each in OPPONENTS if stays(MISSIONS[each[0]], *each) is None]
SEARCHES = frozenset(
    f"up-{each}"
    for each in (
        "full-reset-search",
        "set-target-point",
        "filter-distance",
        "find-remote",
        "find-local",
        "remove-objects",
        "reset-group",
    )
)
MODIFY: dict[str, Callable[[int, int], int]] = {
    **{"g:=": lambda _, new: new, "g:-": operator.sub, "c:-": operator.sub},
    **{"g:+": operator.add, "c:+": operator.add, "c:*": operator.mul},
}
TOWN, BARRACKS = rome_id("Town Center"), rome_id("Barracks")
HOUSE, TOWER, WONDER = rome_id("House"), rome_id("Watch Tower"), rome_id("Wonder")
CLUBMAN = str(rome_id("Clubman"))


@cache
def _script(mission: str, number: int) -> str:
    return script_for(MISSIONS[mission], mission, number)


@dataclass
class _Player:
    """What one player has, and the goals of the rules that say whether he gives up."""

    units: dict[str, int] = field(default_factory=dict)  # By id, and villagers by their name.
    buildings: dict[str, int] = field(default_factory=dict)
    soldiers: int = 0
    ships: int = 0
    food: int = 0
    can: bool = False  # Whether he can pay for a soldier and train one.
    near: int = 0  # Foes and buildings near the first man of his last attack.
    group: int | None = None  # Who left for the last attack and is left.
    time: int = 0
    goals: dict[str, int] = field(default_factory=dict)
    off: set[int] = field(default_factory=set)
    signals: list[int] = field(default_factory=list)
    gone_at: int | None = None

    def _value(self, word: str) -> int:
        return self.goals.get(word, 0) if word.startswith("gl-") else int(word)

    def _true(self, fact: str) -> bool:  # noqa: PLR0911 one return for each kind of fact
        words = fact.split()
        if (held := of_goals(words, self._value)) is not None:
            return held
        match words:
            case ["can-train" | "can-afford-unit", _]:
                return self.can
            case ["unit-available", _]:
                return True
            case ["housing-headroom", how, value]:
                return COMPARE[how](10, int(value))
            case ["up-group-size", "c:", "wave", how, value]:
                return COMPARE[how](self.group or 0, int(value))
            case [name, how, value]:
                return COMPARE[how](
                    {"game-time": self.time, "food-amount": self.food}.get(name, self._army(name)), int(value)
                )
            case [name, kind, how, value]:
                have = self.units if name == "unit-type-count-total" else self.buildings
                return COMPARE[how](have.get(kind, 0), int(value))
            case _:
                raise ValueError(fact)

    def _army(self, name: str) -> int:
        return {"military-population": self.soldiers, "warboat-count": self.ships}.get(name, 0)

    def _goal_is_set(self, words: list[str]) -> bool:
        """Carry out an action that writes a goal, and say whether it was one."""
        match words:
            case ["set-goal", name, value]:
                self.goals[name] = self._value(value)
            case ["up-get-fact", fact, _, name]:
                self.goals[name] = {"game-time": self.time, "military-population": self.soldiers}[fact]
            case ["up-modify-goal", name, how, value]:
                self.goals[name] = MODIFY[how](self.goals.get(name, 0), self._value(value))
            case ["up-create-group", _, _, "c:", "wave"]:
                self.group = self.soldiers + self.ships
            case ["up-get-search-state", name]:
                self.goals[f"{name}-others"] = self.near
            case _:
                return False
        return True

    def _do(self, action: str, rule: int) -> None:
        words = action.split()
        if self._goal_is_set(words):
            return
        match words:
            case [word, *_] if word in SEARCHES:
                pass
            case ["set-strategic-number", "262", _]:  # A new wave takes walls by itself no more (breach.per).
                pass
            case ["up-create-group", _, _, "c:", "wave"]:
                self.group = self.soldiers + self.ships
            case ["set-signal", value]:
                self.signals.append(int(value))
            case ["resign"]:
                self.gone_at = self.time
            case ["disable-self"]:
                self.off.add(rule)
            case _:
                raise ValueError(action)

    def run(self, text: str, until: int) -> None:
        every = text.split("(defrule")[1:]
        ours = [place for place, rule in enumerate(every) if "gl-quit" in rule.split("\n)")[0]]
        rules = every[ours[0] : ours[-1] + 1]  # They stand together, also those that only search.
        parsed = [
            tuple(
                cast("list[str]", re.findall(r"^\s*\((.*)\)\s*$", part, re.MULTILINE))
                for part in rule.split("\n)")[0].split("=>")
            )
            for rule in rules
        ]
        while self.time < until and self.gone_at is None:
            for place, (facts, actions) in enumerate(parsed):
                if place not in self.off and all(self._true(fact) for fact in facts):
                    for action in actions:
                        self._do(action, place)
            self.time += 1


def _start(mission: str, number: int) -> _Player:
    """Give what he has at the start. He is taken to be unable to pay for more."""
    theirs = MISSIONS[mission].players[number - 1]
    player = _Player(food=theirs.food)
    for thing in theirs.objects:
        name = object_name(thing.kind)
        if name == "Villager":
            player.units["villager"] = player.units.get("villager", 0) + 1
        elif name in BUILDINGS:
            player.buildings[str(rome_id(name))] = player.buildings.get(str(rome_id(name)), 0) + 1
        elif name in SHIPS:
            player.ships += 1
        elif name not in HELD | {"Flag"}:
            player.soldiers += 1
    town = all_settings()[mission][str(number)].get("town")
    if town is not None and str(TOWN) in player.buildings and player.food >= 50:
        _ = player.units.setdefault("villager", 1)  # A town that begins without one trains it in its first minute.
    if not player.soldiers and player.food:  # A camp that begins empty trains.
        player.soldiers = sum(all_settings()[mission][str(number)].get("trains", {}).values())
    return player


def _town() -> _Player:
    """A complete town with all that a player can lose."""
    buildings = {str(kind): 1 for kind in (TOWN, BARRACKS, TOWER)} | {str(HOUSE): 9}
    return _Player(units={"villager": 12}, buildings=buildings, soldiers=20, food=900, can=True)


TOWNSMAN = next(each for each in QUITTERS if each[0] == "glory-of-greece-8")


def _gone_after(player: _Player, seconds: int = 1200, of: tuple[str, int] = TOWNSMAN) -> int | None:
    """Play until minute 10 as he is now changed, and say how long after that he gives up."""
    text = _script(*of)
    change: dict[str, object] = {
        name: getattr(player, name) for name in ("units", "buildings", "soldiers", "ships", "food", "can")
    }
    played = _town()
    played.run(text, 600)
    assert played.gone_at is None
    for name, value in change.items():
        setattr(played, name, value)
    played.run(text, 600 + seconds)
    return None if played.gone_at is None else played.gone_at - 600


def _lost(**left: object) -> _Player:
    player = _town()
    player.soldiers, player.food, player.can, player.units = 0, 0, False, {}
    for name, value in left.items():
        setattr(player, name, value)
    return player


def test_a_complete_town_with_nobody_and_nothing_gives_up_at_once() -> None:
    after = _gone_after(_lost())
    assert after is not None
    assert after <= AT_ONCE


def test_one_who_loses_all_soldiers_and_has_a_town_plays_on() -> None:
    town = _town()
    town.soldiers, town.can = 0, False
    assert _gone_after(town) is None


def test_without_a_building_that_trains_villagers_and_houses_do_not_keep_him() -> None:
    bare = _lost(units={"villager": 12}, buildings={str(HOUSE): 9, str(TOWER): 4}, food=900)
    after = _gone_after(bare)
    assert after is not None
    assert after <= 75


def test_a_town_center_and_food_for_a_villager_keep_him_only_until_it_is_clear_that_none_comes() -> None:
    after = _gone_after(_lost(food=400))
    assert after is not None
    assert 180 <= after <= 195


def test_stock_for_soldiers_is_waited_for_but_not_for_ever() -> None:
    after = _gone_after(_lost(can=True, food=400))
    assert after is not None
    assert 180 <= after <= 195


def test_a_villager_in_training_keeps_him() -> None:
    town = _lost(food=400, can=True)
    town.units = {"villager": 1}
    assert _gone_after(town) is None


def test_two_soldiers_do_not_keep_him_when_no_villager_comes() -> None:
    after = _gone_after(_lost(food=400, soldiers=2))
    assert after is not None
    assert 180 <= after <= 195


def test_with_no_villager_to_be_had_three_minutes_long_three_make_the_last_attack() -> None:
    """Whoever cannot come back attacks once, also with food that he cannot turn into anybody."""
    played, text = _beaten(food=300, soldiers=12)
    played.near, played.goals["gl-moved"] = 0, 5
    played.run(text, 770)
    assert played.group is None
    played.run(text, 800)
    assert played.group == 12
    assert played.gone_at is None  # Food for a villager does not call it off: none comes.
    played.soldiers, played.group = 2, 2
    played.run(text, 900)
    assert played.gone_at is not None
    assert played.gone_at - 800 <= AT_ONCE


def test_two_soldiers_left_of_a_beaten_player_do_not_keep_him() -> None:
    after = _gone_after(_lost(soldiers=2, ships=1))
    assert after is not None
    assert after <= AT_ONCE


def test_two_soldiers_left_beside_a_town_that_lives_play_on() -> None:
    town = _town()
    town.soldiers = 2
    assert _gone_after(town) is None


def test_a_wonder_that_stands_keeps_him() -> None:
    assert _gone_after(_lost(buildings={str(WONDER): 1})) is None


def test_who_never_had_a_building_that_trains_is_not_beaten_for_want_of_one() -> None:
    player = _Player(units={"villager": 5})
    player.run(_script(*TOWNSMAN), 1200)
    assert player.gone_at is None


def test_nobody_gives_up_in_the_first_five_minutes() -> None:
    player = _Player()
    player.run(_script(*TOWNSMAN), 1200)
    assert player.gone_at is not None
    assert player.gone_at >= 300


@pytest.mark.parametrize("level", SHARES)
@pytest.mark.parametrize(("mission", "number"), QUITTERS)
def test_the_user_case_and_an_undisturbed_game(mission: str, number: int, level: str) -> None:
    """The rules ask nothing about the level, so it is the same on all three."""
    text = _script(mission, number)
    # The names of the next part follow a rule and are not of it.
    each_rule = [rule.partition("(defconst")[0] for rule in text.split("(defrule")]
    mine = [rule for rule in each_rule if "gl-quit" in rule]
    assert mine
    assert "difficulty" not in "".join(mine)
    quiet = _start(mission, number)
    quiet.run(text, 45 * 60)
    assert quiet.gone_at is None, level
    beaten = _start(mission, number)
    beaten.run(text, 600)
    beaten.units, beaten.soldiers, beaten.ships, beaten.food, beaten.can = {}, 0, 0, 0, False
    _ = beaten.buildings.pop(str(WONDER), None)
    if gift(MISSIONS[mission].players[number - 1], mission):  # What feeds him would else build him new ones.
        beaten.buildings = {str(HOUSE): 9}
    beaten.run(text, 900)
    assert beaten.gone_at is not None
    assert beaten.signals


def test_one_whom_his_buildings_feed_waits_for_what_they_bring() -> None:
    fed = next(each for each in QUITTERS if gift(MISSIONS[each[0]].players[each[1] - 1], each[0]))
    camp = _Player(buildings=_start(*fed).buildings, soldiers=10)  # Those that train his soldiers.
    camp.run(_script(*fed), 600)
    camp.soldiers = 0
    camp.run(_script(*fed), 700)
    assert camp.gone_at is None


@pytest.mark.parametrize(("mission", "number"), OPPONENTS)
def test_everybody_has_the_rule_or_a_reason_not_to(mission: str, number: int) -> None:
    reason = stays(MISSIONS[mission], mission, number)
    assert ("(resign)" in _script(mission, number)) is (reason is None)


@pytest.mark.parametrize(
    ("mission", "number"),
    [
        *(("ascent-of-egypt-12", 2), ("glory-of-greece-5", 2), ("imperium-romanum-2", 5)),
        *(("ave-caesar-1", 3), ("ave-caesar-1", 4), ("yamato-8", 2)),
        *(("glory-of-greece-1", 2), ("voices-of-babylon-8", 2), ("the-first-punic-war-1", 3)),
    ],
)
def test_a_town_whose_buildings_you_must_destroy_gives_up_too(mission: str, number: int) -> None:
    """What he leaves stands, so the goal stays to be done, and nobody hunts his Houses."""
    assert stays(MISSIONS[mission], mission, number) is None


@pytest.mark.parametrize(
    ("mission", "number"),
    [
        ("reign-of-the-hittites-3", 3),  # A War Chest to take.
        ("ascent-of-egypt-8", 2),  # A Stone Thrower to take.
        ("yamato-7", 3),  # An ally.
        ("the-rise-of-rome-5", 3),  # Elephants are sent to him.
        ("yamato-7", 2),  # Declared the winner when the Government Center of Asuka falls.
        ("ave-caesar-1", 2),  # One of the three pirates who are declared the winner when Caesar dies.
    ],
)
def test_who_is_needed_stays(mission: str, number: int) -> None:
    assert stays(MISSIONS[mission], mission, number) is not None


@pytest.mark.parametrize("name", ["at war", "at peace"])
def test_the_suite_shows_our_message_when_one_gives_up(name: str) -> None:
    (entry,) = (each for each in GOODS if each.name == f"trade with one who gave up, {name}")
    scenario = built([entry]).scenario
    said = [
        (condition.ai_signal, effect.message)
        for trigger in scenario.trigger_manager.triggers
        for condition in trigger.conditions
        for effect in trigger.effects
        if "gave up" in effect.message
    ]
    (number,) = (
        place
        for place, player in enumerate(scenario.player_manager.players)
        if (player.tribe_name or "").startswith("Quitter")
    )
    assert said == [(90 + number, f"The Quitter {name} gave up.")]
    assert f"(set-signal {90 + number})" in str(scenario.player_manager.players[number].ai_script)


def test_the_message_names_him() -> None:
    assert told_as(MISSIONS["glory-of-greece-8"].players[3].name) == "The Persian Army gave up."
    assert told_as("Akkadians") == "The Akkadians gave up."
    assert told_as("Marc\u00a0Antony") == "Marc Antony gave up."


def test_who_has_no_article_is_somebody_in_the_missions() -> None:
    called = {player.name.replace("\u00a0", " ") for mission in MISSIONS.values() for player in mission.players}
    assert called >= CITIES


@pytest.mark.parametrize("name", list(MISSIONS))
def test_whoever_resigns_is_announced(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """The message was written from the file's stances, in which some whom we make enemies were still neutral."""
    scenario = blank()
    monkeypatch.setattr(layout, "blank", lambda: scenario)
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    _ = layout.triggers_of(load(mission), name, switched_on())
    said = {
        condition.ai_signal - SIGNAL
        for trigger in scenario.trigger_manager.triggers
        if "gives up" in trigger.name
        for condition in trigger.conditions
    }
    resigns = {player.number for player in MISSIONS[name].players[1:] if "(resign)" in _script(name, player.number)}
    assert said == resigns


FED = [each for each in QUITTERS if gift(MISSIONS[each[0]].players[each[1] - 1], each[0])]


@pytest.mark.parametrize(("mission", "number"), FED)
def test_whoever_is_fed_waits_as_long_as_he_can_train_again(mission: str, number: int) -> None:
    """A fleet that lives on its buildings has no villagers, and the wood of one ship may take seven minutes."""
    player = _start(mission, number)
    player.run(_script(mission, number), 600)
    player.units, player.soldiers, player.ships, player.food, player.can = {}, 0, 0, 0, False
    player.run(_script(mission, number), 1500)
    assert player.gone_at is None


@pytest.mark.parametrize(("mission", "number"), FED)
def test_whoever_is_fed_gives_up_when_nothing_left_trains_his_soldiers(mission: str, number: int) -> None:
    player = _start(mission, number)
    player.run(_script(mission, number), 600)
    player.units, player.soldiers, player.ships, player.food, player.can = {}, 0, 0, 0, False
    player.buildings = {str(HOUSE): 5, str(TOWN): 1}
    player.run(_script(mission, number), 900)
    assert player.gone_at is not None


@pytest.mark.parametrize("name", list(MISSIONS))
def test_every_defeat_has_a_winner_who_never_resigns(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Some defeats of yours are declared as the victory of an enemy, and we do not know that it works once he left.

    A Wonder that counts down stands, and its owner does not resign while it does.
    """
    scenario = blank()
    monkeypatch.setattr(layout, "blank", lambda: scenario)
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    original = load(mission)
    _ = layout.triggers_of(original, name, switched_on(), dict.fromkeys(original.messages, "words"))
    winners: dict[str, set[int]] = {}
    for trigger in scenario.trigger_manager.triggers:
        for effect in trigger.effects:
            if effect.effect_type == EffectId.DECLARE_VICTORY and effect.source_player != you(original).number:
                defeat = trigger.name.partition(" wins: ")[2] or trigger.name
                if "a Wonder for" not in defeat:
                    winners.setdefault(defeat, set()).add(effect.source_player)
    settled = all_settings().get(name, {})
    for defeat, players in winners.items():
        assert any(str(each) not in settled or "(resign)" not in _script(name, each) for each in players), defeat


def test_the_town_that_you_convert_gives_up_although_its_clubmen_stand() -> None:
    """The owner, 2026-12-30: you convert yellow, it resigns, and then it is you against red."""
    number, lost = 3, 5 * 60
    script = _script("voices-of-babylon-1", number)
    town = _Player(units={"villager": 7, CLUBMAN: 4}, buildings={str(TOWN): 1, str(BARRACKS): 1}, soldiers=4, food=120)
    town.run(script, lost)
    assert town.gone_at is None
    town.units["villager"] = 0
    town.run(script, lost + 30)
    assert town.gone_at is None
    town.units["villager"] = 1  # His food buys one more, which keeps him in no longer.
    town.run(script, lost + 10 * 60)
    assert town.gone_at is not None
    assert town.gone_at <= lost + 2 * 60
    assert town.signals == [SIGNAL + number]


def test_nobody_hunts_the_last_villager_of_the_town_that_you_convert() -> None:
    script = _script("voices-of-babylon-1", 3)
    town = _Player(units={"villager": 2}, buildings={str(TOWN): 1, str(BARRACKS): 1, str(HOUSE): 3})
    town.run(script, 5 * 60)
    town.buildings = {str(HOUSE): 3}
    town.run(script, 10 * 60)
    assert town.gone_at is not None
    assert 6 * 60 <= town.gone_at <= 7 * 60


def test_the_town_that_you_convert_sends_no_wave() -> None:
    assert "set-goal gl-quit-gone -2" not in _script("voices-of-babylon-1", 3)


def _beaten(of: tuple[str, int] = TOWNSMAN, **left: object) -> tuple[_Player, str]:
    """Play a town to minute 10, then take everything but `left`."""
    played, text = _town(), _script(*of)
    played.run(text, 600)
    gone: dict[str, object] = {"soldiers": 0, "food": 0, "can": False, "units": {}}
    for name, value in (gone | left).items():
        setattr(played, name, value)
    return played, text


AT_ONCE = 8  # Seconds: two looks and the message.
ACADEMY = rome_id("Academy")  # Where the soldiers of TOWNSMAN come from.
BARRACKS_ONLY = {str(ACADEMY): 1}
TOWN_AND_BARRACKS = {str(TOWN): 1, str(ACADEMY): 1}


def test_without_food_for_a_villager_and_the_price_of_a_soldier_he_goes_at_once() -> None:
    after = _gone_after(_lost(buildings=TOWN_AND_BARRACKS))
    assert after is not None
    assert after <= AT_ONCE


def test_without_a_town_center_he_goes_at_once_also_with_a_full_stock() -> None:
    after = _gone_after(_lost(buildings=BARRACKS_ONLY, food=900, can=True))
    assert after is not None
    assert after <= AT_ONCE


def test_with_food_for_a_villager_he_stays_and_must_train_one() -> None:
    played, text = _beaten(food=300)
    played.run(text, 700)
    assert played.gone_at is None
    played.units = {"villager": 1}  # One in training counts.
    played.run(text, 1500)
    assert played.gone_at is None
    stuck, text = _beaten(food=300)  # None comes: no room, or somebody stands before the door.
    stuck.run(text, 1500)
    assert stuck.gone_at is not None
    assert 180 <= stuck.gone_at - 600 <= 190


def test_with_the_price_of_a_soldier_he_stays_until_it_is_spent() -> None:
    played, text = _beaten(can=True, buildings=TOWN_AND_BARRACKS)
    played.run(text, 1500)
    assert played.gone_at is None
    played.can = False
    played.run(text, 1600)
    assert played.gone_at is not None
    assert played.gone_at - 1500 <= AT_ONCE


def test_a_building_whose_soldiers_he_never_trains_counts_for_nothing() -> None:
    buildings = {str(TOWN): 1, str(rome_id("Dock")): 2, str(rome_id("Temple")): 1}
    after = _gone_after(_lost(buildings=buildings, can=True))
    assert after is not None
    assert after <= AT_ONCE


def test_the_last_twelve_attack_once_and_he_resigns_when_they_have_fallen() -> None:
    played, text = _beaten(soldiers=12)
    played.near = 3  # They fight in your town.
    played.run(text, 700)
    assert played.group == 12
    assert played.gone_at is None
    played.soldiers, played.group = 2, 2
    played.run(text, 800)
    assert played.gone_at is not None
    assert played.gone_at - 700 <= AT_ONCE
    assert played.signals == [SIGNAL + TOWNSMAN[1]]


def test_two_soldiers_make_no_last_attack() -> None:
    played, text = _beaten(soldiers=2)
    played.run(text, 700)
    assert played.group is None
    assert played.gone_at is not None
    assert played.gone_at - 600 <= AT_ONCE


@pytest.mark.parametrize(("moved", "seconds"), [(0, 60), (5, 300)])
def test_a_last_attack_that_gets_nowhere_ends(moved: int, seconds: int) -> None:
    """Stuck before a wall or on his island after a minute, and marching without ever meeting anybody after five."""
    played, text = _beaten(soldiers=12)
    played.goals["gl-moved"] = moved
    played.run(text, 1500)
    assert played.gone_at is not None
    assert seconds <= played.gone_at - 600 <= seconds + 10


def test_a_villager_again_calls_the_last_attack_off() -> None:
    played, text = _beaten(soldiers=12)
    played.run(text, 630)
    assert played.group == 12
    played.units = {"villager": 1}
    played.run(text, 1500)
    assert played.gone_at is None


def test_whom_the_mission_only_stands_there_makes_no_last_attack() -> None:
    guard = next(
        each
        for each in QUITTERS
        if "town" not in all_settings()[each[0]][str(each[1])]
        and gift(MISSIONS[each[0]].players[each[1] - 1], each[0]) is None
    )
    assert "gl-quit-gone -1" in _script(*guard)
    assert "set-goal gl-quit-gone -2" not in "".join(
        rule for rule in _script(*guard).split("(defrule") if "gl-quit" in rule
    )


def test_a_fed_town_with_a_town_center_and_food_has_the_same_chance_as_others() -> None:
    mission, number = "reign-of-the-hittites-2", 5
    town = _start(mission, number)
    town.run(_script(mission, number), 600)
    town.units, town.buildings, town.food, town.soldiers = {}, {str(TOWN): 1}, 900, 0
    town.run(_script(mission, number), 700)
    assert town.gone_at is None


def test_the_last_attack_is_made_once() -> None:
    """A villager who comes and dies does not send them again: he goes when he is beaten after that."""
    played, text = _beaten(soldiers=12)
    played.near = 3
    played.run(text, 620)
    assert played.group == 12
    played.units, played.group = {"villager": 1}, None
    played.run(text, 700)
    played.units = {}
    played.run(text, 900)
    assert played.group is None
    assert played.gone_at is not None
    assert played.gone_at - 700 <= AT_ONCE


def test_a_wonder_keeps_a_town_that_only_guards_also_with_food() -> None:
    mission, number = "glory-of-greece-3", 3
    town = _Player(buildings={str(TOWN): 1, str(WONDER): 1}, food=400)
    town.run(_script(mission, number), 1500)
    assert town.gone_at is None


@pytest.mark.parametrize(("mission", "number"), QUITTERS)
def test_no_other_group_is_picked_while_the_last_attack_is_on(mission: str, number: int) -> None:
    """A wave of the usual kind would take its place, and those of the last one would stand without orders."""
    text = _script(mission, number)
    if f"set-goal gl-quit-gone {LAST}" not in text:
        return
    assert "(up-modify-goal gl-next-wave g:+ gl-pause)\n)" in text
    for rule in rules(text):
        facts, _, actions = rule.partition("=>")
        if re.search(r"up-create-group \S+ \S+ c:", actions) and "(true)" not in facts:
            waits = (f"(up-compare-goal {GONE_GOAL} >= -1)", "g:>= gl-next-wave)")
            assert any(each in facts for each in waits), rule


def test_nobody_who_attacks_by_ship_can_walk_to_your_town() -> None:
    """So only his warships make his last attack. Who could walk would have to send his soldiers too."""
    checked = 0
    for mission, players in all_settings().items():
        original = MISSIONS[mission]
        town = [each for each in original.players[0].objects if object_name(each.kind) in BUILDINGS]
        town = town or [each for each in original.players[0].objects if object_name(each.kind) == "Villager"]
        for number, settings in players.items():
            if settings.get("attack", {}).get("how") != "ships" or stays(original, mission, int(number)):
                continue
            player = original.players[int(number) - 1]
            assert all(over_water(original, player, (int(each.x), int(each.y))) for each in town), (mission, number)
            checked += 1
    assert checked


def test_the_last_attack_marches_although_the_wave_before_found_nobody() -> None:
    played, text = _town(), _script("ave-caesar-2", 3)  # Who goes home when he finds nobody.
    played.run(text, 600)
    played.units, played.soldiers, played.food, played.can = {}, 12, 0, False
    played.goals |= {"gl-gave-up": 1}
    played.run(text, 610)
    assert played.group == 12
    assert played.goals["gl-left"] == 2  # As every new wave says.
    assert played.goals["gl-gave-up"] == 0


@pytest.mark.parametrize(("mission", "number"), QUITTERS)
def test_the_last_attack_forgets_all_that_a_new_wave_forgets(mission: str, number: int) -> None:
    text = _script(mission, number)
    if f"set-goal gl-quit-gone {LAST}" not in text:
        return
    parts = [rule.partition("\n)")[0].partition("=>") for rule in text.split("(defrule")[1:]]
    sends = {facts for facts, _, actions in parts if "(set-goal gl-quit-told -1)" in actions}
    done = "".join(actions for facts, _, actions in parts if facts in sends)
    for facts, _, actions in parts:
        if facts.strip() in {"(goal gl-left 1)", "(goal gl-left 2)"} and "set-goal gl-left" not in actions:
            for action in actions.split("\n"):
                assert action in done, action


def test_what_a_new_wave_forgets_is_read_past_a_comment() -> None:
    reset = "(defrule\n    (goal gl-left 2)  ; Not 1.\n=>\n    (set-goal gl-stuck 0)  ; As anew.\n)\n"
    send = "(defrule\n    (true)\n=>\n    (set-goal gl-quit-gone -2)\n    (set-goal gl-quit-told -1)\n)\n"
    assert around_the_last_attack(reset + send).count("(set-goal gl-stuck 0)") == 2


def test_the_map_of_the_last_attack_gives_the_beaten_one_our_rules() -> None:
    script = str(built([beaten.ENTRY]).scenario.player_manager.players[2].ai_script)  # Gaia, you, then him.
    assert "set-goal gl-quit-gone -2" in script
    has_no_mistake(script)


def test_a_last_attack_at_your_wall_ends_when_nothing_changes_for_two_minutes() -> None:
    """Your buildings behind the wall are near, so he has met somebody, and nothing more happens."""
    played, text = _beaten(soldiers=12)
    played.near, played.goals["gl-moved"] = 3, 0
    played.run(text, 1500)
    assert played.gone_at is not None
    assert 120 <= played.gone_at - 600 <= 130


@pytest.mark.parametrize("changes", ["near", "soldiers"])
def test_a_last_attack_ends_ten_minutes_after_it_left_whatever_happens(changes: str) -> None:
    played, text = _beaten(soldiers=40)
    played.near, played.goals["gl-moved"] = 9, 0
    for second in range(690, 1180, 90):  # Something changes every time before two minutes are over.
        played.run(text, second)
        assert played.gone_at is None, second
        setattr(played, changes, getattr(played, changes) - 1)
    played.run(text, 1500)
    assert played.gone_at is not None
    assert 600 <= played.gone_at - 600 <= 610


FISHING_BOAT = str(rome_id("Fishing Boat"))
DOCKS = (45, 47, 51, 133)  # One for each age.
TRAINS_BOATS = ("glory-of-greece-5", 3)  # Fishing Boat stands among those whom his script trains.


# The owner: "fishing ships shouldn't keep them in the game if there's no dock". Who has a villager stays for him.
def test_without_a_dock_his_fishing_ships_are_nobody() -> None:
    after = _gone_after(_lost(buildings=TOWN_AND_BARRACKS, units={FISHING_BOAT: 3}), of=TRAINS_BOATS)
    assert after is not None
    assert after <= AT_ONCE


@pytest.mark.parametrize("dock", DOCKS)
def test_with_a_dock_of_any_age_they_keep_him(dock: int) -> None:
    buildings = TOWN_AND_BARRACKS | {str(dock): 1}
    assert _gone_after(_lost(buildings=buildings, units={FISHING_BOAT: 3}), of=TRAINS_BOATS) is None


def test_who_trains_fishing_ships_is_not_held_to_have_soldiers_in_them() -> None:
    played = _Player(units={FISHING_BOAT: 3})
    played.run(_script(*TRAINS_BOATS), 900)
    assert played.gone_at is not None


@pytest.mark.parametrize("dock", [{}, {str(rome_id("Dock")): 1}])
def test_a_last_attack_does_not_wait_for_trading_ships(dock: dict[str, int]) -> None:
    """With its men fallen it is over, whatever fishing and trade ships he still has and whether a Dock stands."""
    boats = {FISHING_BOAT: 3, str(rome_id("Trade Boat")): 2}
    played, text = _beaten(("yamato-8", 2), soldiers=12, buildings=BARRACKS_ONLY)  # He walks, and has fishing ships.
    played.near = 3  # They fight in your town.
    played.run(text, 700)
    assert played.group == 12
    assert played.gone_at is None
    played.soldiers, played.group, played.units, played.buildings = 0, 0, boats, BARRACKS_ONLY | dock
    played.run(text, 1400)
    if not dock:
        assert played.gone_at is not None
        assert played.gone_at - 700 <= AT_ONCE
    else:
        assert played.group == 0  # No ship was picked to go on.


def test_every_opponent_can_be_asked_for_trading_ships() -> None:
    """Some things of an original have no number in Return of Rome, and the question stumbled over them."""
    with_ships = [each for each in OPPONENTS if has_trading_ships(MISSIONS[each[0]], *each)]
    assert TRAINS_BOATS in with_ships
