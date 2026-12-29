"""Writes the ends of invented missions, and says what each trigger asks for."""

import re
from collections.abc import Iterable
from pathlib import Path
from typing import cast

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from made_up import Invented, Person, Wish, mission_file

from ror_missions import changes
from ror_missions.campaigns import Mission
from ror_missions.camps import BUILDINGS, camps, gaia
from ror_missions.comfort import Comfort, switched_on
from ror_missions.countdown import HELD_SECONDS
from ror_missions.cursor import UnreadableError
from ror_missions.documents import campaign_slug
from ror_missions.ending import end
from ror_missions.goals import described, must_build
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import convert, diplomacy_hint, laid_out, short_name, triggers_of
from ror_missions.names import object_name
from ror_missions.originals import CONDITIONS, read
from ror_missions.sources import SEARCH_RADIUS
from scenarios.library import Scenario, Trigger, fields_of, opened

RULES = Path(__file__).parents[1] / "rules"
YOU, FOE, PRIEST = 1, 2, 125
BARRACKS, TOWER, VILLAGER, WONDER, CLUBMAN, ARTIFACT, DISCOVERY = 12, 199, 83, 276, 73, 159, 10
DOCK, LEGION, SCIPIO, XU_FU = 45, 282, 379, 444
STANDARD, CONQUEST, CUSTOM = 0, 1, 4
BESIDE = 7  # Tiles: the 4 at which a town of nobody is handed over, and some to spare.
FIELDS = (
    *("unit_object", "next_object", "source_player", "object_list"),
    *("object_group", "quantity", "attribute", "technology"),
)


def _wish(kind: str, **more: int) -> Wish:
    """Make a goal. What it does not name is 0 or -1, as in the files."""
    asked = {"thing": 0, "player": 0, "number": 0, "amount": 0, "moved": -1, "target": -1} | more
    thing, player, number, amount, moved, target = asked.values()
    return CONDITIONS.index(kind), thing, player, (1.0, 2.0, 3.0, 4.0), number, amount, moved, target


def _ended(invented: Invented, mission: str = "", comfort: Comfort | None = None) -> list[Trigger]:
    invented.size = (10, 10)
    original = read(mission_file(invented))
    scenario, numbers = laid_out(original)
    _ = end(scenario, original, numbers, mission, comfort or Comfort())
    count = triggers_of(original, mission, comfort or Comfort())
    assert len(scenario.trigger_manager.triggers) == count
    _SCENARIOS.append(scenario)  # The library forgets a scenario that nobody holds.
    return scenario.trigger_manager.triggers


_SCENARIOS: list[Scenario] = []


def _asks(trigger: Trigger) -> set[str]:
    """Say each condition as one text, such as `CAPTURE_OBJECT unit_object=4 source_player=1`."""
    found: set[str] = set()
    for each in trigger.conditions:
        values = {name: cast("int | None", getattr(each, name, None)) for name in FIELDS}
        words = [f"{name}={value}" for name, value in values.items() if value not in (None, -1)]
        found.add(" ".join([ConditionId(each.condition_type).name, *words]))
    return found


def _wins(triggers: Iterable[Trigger], winner: int = YOU) -> list[set[str]]:
    return [
        _asks(trigger)
        for trigger in triggers
        if any(
            each.effect_type == EffectId.DECLARE_VICTORY and each.source_player == winner and each.enabled == 1
            for each in trigger.effects
        )
    ]


def _mission(
    *wishes: Wish, mode: int = CUSTOM, conquest: int = 0, together: int = 0, theirs: tuple[Wish, ...] = ()
) -> Invented:
    """Two enemies. On the new map the objects 5, 1, 2, 3 and 4 have the numbers 1 to 5, because nobody comes first."""
    mine = [(1, VILLAGER, 1.5, 1.5), (2, VILLAGER, 2.5, 1.5)]
    his = [(3, BARRACKS, 5.0, 5.0), (4, ARTIFACT, 6.5, 6.5)]
    you = Person("You", human=True, enemies=(2,), wishes=list(wishes), objects=mine)
    foe = Person("Foe", enemies=(1,), wishes=list(theirs), objects=his)
    settings = (conquest, 0, 0, 0, 0, 0, together)
    return Invented([you, foe], neutral=[(5, ARTIFACT, 7.5, 7.5)], mode=mode, settings=settings)


@pytest.mark.parametrize(
    ("wish", "asked"),
    [
        (_wish("capture", target=4), ["CAPTURE_OBJECT unit_object=5 source_player=1"]),
        (_wish("destroy", target=3), ["DESTROY_OBJECT source_player=1 unit_object=4"]),
        (_wish("bring to an area", moved=4), ["BRING_OBJECT_TO_AREA unit_object=5"]),
        (_wish("bring to an object", moved=4, target=3), ["BRING_OBJECT_TO_OBJECT unit_object=5 next_object=4"]),
        (_wish("defeat a player", player=FOE), ["PLAYER_DEFEATED source_player=2"]),
        (_wish("have", number=0, amount=800), ["ACCUMULATE_ATTRIBUTE source_player=1 quantity=800 attribute=0"]),
        (_wish("have", number=2, amount=5), ["ACCUMULATE_ATTRIBUTE source_player=1 quantity=5 attribute=2"]),
        (_wish("have", number=11, amount=7), ["ACCUMULATE_ATTRIBUTE source_player=1 quantity=7 attribute=11"]),
        (_wish("have", number=6, amount=2), ["RESEARCH_TECHNOLOGY source_player=1 technology=101"]),
        # The file that asks for none: nothing may be left.
        (_wish("destroy several", player=FOE), ["PLAYER_DEFEATED source_player=2"]),
        # Those who stand at the start.
        (
            _wish("destroy several", thing=VILLAGER, player=YOU, number=2),
            ["DESTROY_OBJECT source_player=1 unit_object=2", "DESTROY_OBJECT source_player=1 unit_object=3"],
        ),
        # A Barracks can have the form of any age.
        (
            _wish("destroy all", thing=BARRACKS, player=FOE),
            [f"OWN_FEWER_OBJECTS source_player=2 object_list={kind} quantity=0" for kind in (12, 20, 132, 498)],
        ),
        (
            _wish("destroy all", thing=VILLAGER, player=FOE),
            ["OWN_FEWER_OBJECTS source_player=2 object_group=4 quantity=0"],
        ),
    ],
)
def test_each_goal_becomes_what_a_trigger_can_see(wish: Wish, asked: list[str]) -> None:
    ((*found,),) = _wins(_ended(_mission(wish)))
    assert {tuple(sorted(each.split())) for each in found} == {tuple(sorted(each.split())) for each in asked}


def _kinds(asked: set[str]) -> set[str]:
    return set(re.findall(r"object_list=(\d+)", " ".join(asked)))


def test_goals_of_one_kind_look_at_the_same_form() -> None:
    """Twelve docks with four forms each would be millions of triggers."""
    docks = [_wish("create in an area", thing=DOCK, number=1 + each % 2) for each in range(12)]
    wins = _wins(_ended(_mission(*docks)))
    assert sorted(map(sorted, map(_kinds, wins))) == [["133"], ["45"], ["47"], ["51"]]


def test_what_a_technology_makes_better_counts_by_its_class() -> None:
    """Things may keep the id that they were made with (F-0010), so 10 Legions could have four ids."""
    ((*towers,),) = _wins(_ended(_mission(_wish("create in an area", thing=TOWER, number=2))))
    assert set(towers) == {
        "RESEARCH_TECHNOLOGY source_player=1 technology=12",
        "OBJECTS_IN_AREA source_player=1 object_group=52 quantity=2",
    }
    triggers = _ended(_mission(_wish("create in an area", thing=LEGION, number=10)))
    ((*legions,), converted) = _wins(triggers)
    assert converted == {"OBJECTS_IN_AREA source_player=1 object_list=473 quantity=10"}
    assert "RESEARCH_TECHNOLOGY source_player=1 technology=77" in legions
    assert "OBJECTS_IN_AREA source_player=1 object_group=6 quantity=10" in legions
    (win, _) = (each for each in triggers if each.name.startswith("You (1) wins"))
    others = {each.object_list for each in win.conditions if each.inverted == 1}
    assert others == {281, 531, 93, 358, 359}


def test_goals_of_two_kinds_look_at_every_pair() -> None:
    wins = _wins(_ended(_mission(_wish("create", thing=DOCK, number=1), _wish("create", thing=BARRACKS, number=1))))
    assert len(wins) == 4 * 4
    assert len({frozenset(_kinds(each)) for each in wins}) == 16


def test_a_wonder_must_stand_before_its_fall_counts() -> None:
    """The first version of the owner's older mission was won in the first second.

    The script of the builder says when it is lost, and that only after it was begun, finished or not.
    """
    finished, *wins = _ended(_mission(_wish("destroy several", thing=WONDER, player=FOE, number=1)))
    assert _asks(finished) == {"OWN_OBJECTS source_player=2 object_list=276 quantity=1"}
    signalled, defeated, stood = _wins(wins)
    assert [condition.ai_signal for condition in wins[0].conditions] == [62]
    assert signalled == {"AI_SIGNAL"}
    assert defeated == {"PLAYER_DEFEATED source_player=2"}
    assert any(each.startswith("VARIABLE_VALUE") for each in stood)  # Not before one stood.


def test_all_goals_count_together_and_conquest_is_a_way_of_its_own() -> None:
    goals = (_wish("capture", target=4), _wish("capture", target=5))
    fall = {"PLAYER_DEFEATED source_player=2"}
    both, conquest = _wins(_ended(_mission(*goals, mode=CONQUEST, conquest=1)))
    assert len(both) == 2
    assert conquest == fall
    assert len(_wins(_ended(_mission(*goals)))) == 1
    # Where the file asks for all goals together, we follow the objectives.
    assert len(_wins(_ended(_mission(*goals, conquest=1, together=1)))) == 1
    assert _wins(_ended(_mission(_wish("defeat a player", player=FOE), mode=CONQUEST, conquest=1))) == [fall]


def test_an_opponent_wins_by_his_own_goal() -> None:
    triggers = _ended(_mission(_wish("capture", target=5), theirs=(_wish("destroy", target=1),)))
    assert _wins(triggers, FOE) == [{"DESTROY_OBJECT unit_object=2 source_player=1"}]
    assert "You lose" in "\n".join(described(read(mission_file(_mission(theirs=(_wish("destroy", target=1),))))))


def test_comfort_names_the_players_who_must_fall() -> None:
    mission = _mission(_wish("capture", target=5))
    assert len(_wins(_ended(mission, "raid-1", Comfort(conquest={"raid-2": [2]})))) == 1
    assert {"PLAYER_DEFEATED source_player=2"} in _wins(_ended(mission, "raid-1", Comfort(conquest={"raid-1": [2]})))


def test_the_standard_rules_count_for_everybody() -> None:
    """All Artifacts for 2000 years, or a Wonder. Whoever loses one begins again."""
    triggers = _ended(_mission(mode=STANDARD, conquest=1))
    held = {trigger.name: trigger for trigger in triggers if "2000 years" in trigger.name}
    assert len(held) == 4
    for trigger in held.values():
        assert [each.quantity for each in trigger.conditions] == [HELD_SECONDS]
    counted = [trigger.conditions[0].variable for trigger in held.values()]
    assert len(set(counted)) == 4  # Each time has a variable of its own.
    by_id = {trigger.trigger_id: trigger for trigger in triggers}
    (starts,) = (each for each in triggers if each.name.startswith("You (1) holds all Artifacts"))
    woken = [by_id[each.trigger_id] for each in starts.effects if each.effect_type == EffectId.ACTIVATE_TRIGGER]
    (counts, *breaks, right) = woken
    assert right.name.endswith("the counter set right")
    (timer,) = (each.timer for each in starts.effects if each.effect_type == EffectId.DISPLAY_TIMER)
    (win,) = (each for each in held.values() if each.name.startswith("You (1) wins: holds all Artifacts"))
    assert (counts.enabled, counts.looping) == (0, 1)
    assert counts.conditions[0].timer == counts.effects[0].quantity
    assert HELD_SECONDS % counts.conditions[0].timer == 0
    assert counts.effects[0].variable == win.conditions[0].variable
    assert len(breaks) == 2
    for one in breaks:
        effects = [(EffectId(each.effect_type).name, each.trigger_id) for each in one.effects]
        assert ("DEACTIVATE_TRIGGER", counts.trigger_id) in effects
        (cleared,) = (each.timer for each in one.effects if each.effect_type == EffectId.CLEAR_TIMER)
        assert cleared == timer  # The counter on the screen goes too (test_countdown.py).
        assert ("ACTIVATE_TRIGGER", starts.trigger_id) in effects
        (zero,) = (each for each in one.effects if each.effect_type == EffectId.CHANGE_VARIABLE)
        assert (zero.variable, zero.quantity, zero.operation) == (win.conditions[0].variable, 0, 1)


def test_everybody_finds_a_discovery_for_himself() -> None:
    mission = _mission(_wish("have", number=13, amount=2), theirs=(_wish("have", number=13, amount=2),))
    mission.neutral += [(6, DISCOVERY, 0.5, 0.5), (7, DISCOVERY, 9.5, 9.5)]
    triggers = _ended(mission)
    visits = [each for each in triggers if "finds the Discovery" in each.name]
    assert [(each.conditions[0].source_player, each.effects[0].variable) for each in visits] == [
        *[(1, 0), (1, 0)],
        *[(2, 1), (2, 1)],
    ]
    for each in visits:
        look = each.conditions[0]
        assert 0 <= look.area_x1 <= look.area_x2 <= 9
        assert 0 <= look.area_y1 <= look.area_y2 <= 9


def test_a_town_goes_to_war_when_you_are_no_ally_any_more() -> None:
    """In The Great Hunt the first Elamites are your ally, until you make them neutral or an enemy."""
    you = Person("You", human=True, neutral=(2,), objects=[(1, PRIEST, 1.5, 1.5)])
    town = Person("Town", neutral=(1,), objects=[(2, CLUBMAN, 5.5, 5.5)])
    mission = Invented([you, town], mode=CUSTOM, settings=(0,) * 7)
    triggers = _ended(mission, "voices-of-babylon-5")
    (war,) = (each for each in triggers if each.name.startswith("you are no ally of"))
    assert war.enabled == 1
    assert {(each.source_player, each.target_player, each.diplomacy) for each in war.effects} == {(1, 2, 3), (2, 1, 3)}
    timer, stance = war.conditions
    assert timer.timer >= 1  # Not at second 0, before the stances of the start stand.
    assert (stance.quantity, stance.inverted, stance.source_player, stance.target_player) == (0, 1, 1, 2)
    assert "CAPTURE_OBJECT" not in {text.partition(" ")[0] for each in triggers for text in _asks(each)}
    changed = changes.on_top_of(read(mission_file(mission)), "voices-of-babylon-5")
    assert (changed.players[0].stances[1], changed.players[1].stances[0]) == (0, 0)  # The war is your step.


def test_whoever_begins_the_war_himself_still_does() -> None:
    """The Canaanites turn by their own clock, besides the step that you can take."""
    you = Person("You", human=True, neutral=(3,), objects=[(1, PRIEST, 1.5, 1.5)])
    second = Person("Minoans", objects=[(2, CLUBMAN, 4.5, 4.5)])
    third = Person("Canaanites", neutral=(1,), objects=[(3, CLUBMAN, 6.5, 6.5)])
    triggers = _ended(Invented([you, second, third], mode=CUSTOM, settings=(0,) * 7), "ascent-of-egypt-7")
    (turns,) = (each for each in triggers if each.name.endswith("goes to war with you"))
    assert [each.ai_signal for each in turns.conditions] == [3]
    assert len([each for each in triggers if each.name.startswith("you are no ally of")]) == 1


@pytest.mark.parametrize(
    ("mission", "names"),
    [
        ("ascent-of-egypt-7", "the Canaanites"),
        ("voices-of-babylon-5", "the Elamites"),
    ],
)
def test_the_hint_about_diplomacy_names_whom_it_is_about(mission: str, names: str) -> None:
    """It stands behind hints about other things, and it speaks like the mission, without the name of a tool."""
    (found,) = (each for each in all_missions(KEPT) if short_name(each) == mission)
    hint = diplomacy_hint(load(found), mission)
    assert hint == f"To go to war with {names}, open Diplomacy and set them to Neutral or Enemy."


def test_the_hint_of_holy_man_names_both_towns_and_does_not_ask_for_neutral() -> None:
    """You see them as neutral already, so that would begin nothing."""
    (found,) = (each for each in all_missions(KEPT) if short_name(each) == "voices-of-babylon-1")
    hint = diplomacy_hint(load(found), "voices-of-babylon-1")
    assert "Sumerians" in hint
    assert "Akkadians" in hint
    assert "Neutral" not in hint
    assert "attack" not in hint  # A town that trained new men can lose them without a war.


def test_only_a_mission_with_a_chosen_peace_gets_our_hint_about_it(tmp_path: Path) -> None:
    for campaign, number, told in (("Ascent of Egypt", 7, True), ("Ascent of Egypt", 9, False)):
        (mission,) = (each for each in all_missions(KEPT) if (each.campaign, each.number) == (campaign, number))
        saved_to = convert(mission, tmp_path, Comfort(), {})
        assert ("open Diplomacy" in opened(saved_to).message_manager.hints) == told


def test_every_player_who_waits_begins_as_your_ally_and_no_team_is_locked() -> None:
    """Both ways, or the end of the alliance would be true at once. And you must be able to change it."""
    found = 0
    for mission in all_missions(KEPT):
        name = f"{campaign_slug(mission.campaign)}-{mission.number}"
        if not changes.wakes(name):
            continue
        scenario, _ = laid_out(changes.on_top_of(load(mission), name), name)
        assert fields_of(scenario.sections["Diplomacy"])["lock_teams"] == 0
        players = changes.on_top_of(load(mission), name).players
        for number in changes.wakes(name):
            assert (players[0].stances[number - 1], players[number - 1].stances[0]) == (0, 0), name
            found += 1
    assert found == 2


def test_computer_players_who_are_enemies_of_each_other_stay_so() -> None:
    """All of them go for you, and fight each other when they meet (the owner, 2026-12-26).

    In Vengeance the Looters and Babylon, which is only your ally's houses, leave each other alone.
    """
    spared = {"voices-of-babylon-3": {(2, 3), (3, 2)}}
    for mission in all_missions(KEPT):
        name = f"{campaign_slug(mission.campaign)}-{mission.number}"
        before, after = load(mission), changes.on_top_of(load(mission), name)
        for old, new in zip(before.players[1:], after.players[1:], strict=True):
            others = [n for n in range(1, len(before.players)) if (old.number, n + 1) not in spared.get(name, set())]
            assert [old.stances[n] == 3 for n in others] == [new.stances[n] == 3 for n in others], name


# What is known better than from the file


def test_you_lose_at_once_when_somebody_dear_dies() -> None:
    for name, thing, mission in (("Scipio", SCIPIO, "the-rise-of-rome-5"), ("Xu Fu", XU_FU, "yamato-1")):
        invented = _mission(_wish("capture", target=5))
        invented.people[0].objects.append((9, thing, 3.5, 3.5))
        triggers = _ended(invented, mission)
        (dies,) = (each for each in triggers if f"{name} is dead" in each.name)
        assert _wins([dies], FOE)
        assert _wins(triggers, YOU)


def test_the_wonder_of_nineveh_wins_when_it_falls_and_loses_when_it_stands() -> None:
    mission = _mission(_wish("destroy several", thing=WONDER, player=FOE, number=1))
    triggers = _ended(mission, "voices-of-babylon-8")
    falls = [each for each in triggers if _wins([each], YOU)]
    assert [condition.ai_signal for condition in falls[0].conditions] == [62]
    (held,) = (each for each in triggers if "holds a Wonder for 2000 years" in each.name)
    assert _wins([held], FOE)


# What the owner's rules and the game change


def test_wonders_are_off_where_nobody_needs_one() -> None:
    plain = changes.on_top_of(read(mission_file(_mission(_wish("capture", target=5)))), "")
    assert all("Wonder" in player.switched_off for player in plain.players)
    needed = _mission(_wish("create", thing=WONDER, number=1))
    you, foe = changes.on_top_of(read(mission_file(needed)), "").players
    assert ("Wonder" in you.switched_off, "Wonder" in foe.switched_off) == (False, True)


def test_neutral_sides_of_a_fight_begin_at_war() -> None:
    mission = _mission(_wish("capture", target=5))
    mission.people[0].enemies, mission.people[0].neutral = (), (2,)
    you, foe = changes.on_top_of(read(mission_file(mission)), "ascent-of-egypt-5").players
    assert (you.stances[1], foe.stances[0]) == (3, 3)
    assert you.stances[0] != 3


def test_nobody_is_neutral_who_should_live_in_peace() -> None:
    """Soldiers of neutral players fight on sight. Whoever is still neutral here has a reason."""
    left = {
        (campaign_slug(mission.campaign), mission.number, player.number, other)
        for mission in all_missions(KEPT)
        for players in [changes.on_top_of(load(mission), f"{campaign_slug(mission.campaign)}-{mission.number}").players]
        for player in players
        for other in range(1, len(players) + 1)
        if other != player.number and player.stances[other - 1] == changes.NEUTRAL
    }
    assert left == {
        ("the-rise-of-rome", 5, 2, 4),  # Those see them as an enemy.
        ("the-rise-of-rome", 5, 3, 4),
        ("imperium-romanum", 2, 2, 1),  # Nobody of Rome can fight.
        ("voices-of-babylon", 1, 1, 2),  # They see you as an ally, and your Priest can convert them.
        ("voices-of-babylon", 1, 1, 3),
    }


def _documents() -> set[str]:
    return {f"{path.parent.name}-{path.name.partition('-')[0]}" for path in RULES.glob("*/*.md")}


def test_our_lists_name_missions_that_exist() -> None:
    assert len(_documents()) == 61
    assert set(switched_on().conquest) <= _documents()
    assert changes.missions_with_changes() <= _documents()


def test_the_list_of_comfort_is_the_table_that_the_owner_agreed_to() -> None:
    text = (RULES / "README.md").read_text(encoding="utf-8")
    table = text.partition("**To defeat all enemies wins, where it makes sense.**")[2].partition("### Losing")[0]
    row = re.compile(r"\| \[[^]]+\]\(([a-z0-9-]+)/(\d+)-[^)]*\) \| yes([^|]*)\|")
    agreed = {
        f"{found[1]}-{found[2]}": [int(name[0][1]) for name in re.finditer(r"\(\d\)", found[3])]
        for found in row.finditer(table)
    }
    assert switched_on().conquest == agreed


def test_every_mission_that_ends_otherwise_stands_in_the_rules() -> None:
    """The Battle of Tunis needs no change, because the goals of the file are what counts there."""
    told = {
        f"{path.parent.name}-{path.name.partition('-')[0]}"
        for path in RULES.glob("*/*.md")
        if "### Won and lost otherwise than the file says" in path.read_text(encoding="utf-8")
    }
    # Who has to build something does not win by conquest. In three of those missions the file never counted it.
    counted = BUILD - {"ascent-of-egypt-2", "ascent-of-egypt-11", "imperium-romanum-2"}
    # Nor does who can never build. These are the ones of them whose file counts it and whom nothing else changes.
    never = {"yamato-2", "yamato-3"}
    assert {mission for mission in _documents() if changes.ends(mission)} | counted | never == told


# What it refuses


@pytest.mark.parametrize(
    ("mission", "problem"),
    [
        (_mission(_wish("capture", target=77)), "needs object 77"),
        (_mission(_wish("have", number=99, amount=1)), "count stock 99"),
        (_mission(_wish("destroy several", thing=VILLAGER, player=YOU, number=5)), "cannot count how many are lost"),
        (_mission(_wish("have", number=0, amount=1)), ""),
    ],
)
def test_refuses_a_goal_that_no_trigger_sees(mission: Invented, problem: str) -> None:
    if not problem:
        mission.settings = (0, 3, 0, 0, 0, 0, 0)
        problem = "do not build yet"
    with pytest.raises(UnreadableError, match=problem):
        _ = _ended(mission)


def test_the_person_hears_that_the_time_of_an_opponent_has_begun() -> None:
    """The message about a Wonder or the Artifacts goes to him, whoever holds them."""
    invented = _mission(mode=STANDARD)
    invented.neutral = [(9, ARTIFACT, 5.0, 5.0)]
    told = [
        effect.source_player
        for trigger in _ended(invented)
        for effect in trigger.effects
        if effect.effect_type == EffectId.DISPLAY_INSTRUCTIONS
    ]
    assert told
    assert set(told) == {YOU}


BUILD = {
    *("ascent-of-egypt-2", "ascent-of-egypt-9", "ascent-of-egypt-11", "glory-of-greece-1", "glory-of-greece-2"),
    *("glory-of-greece-8", "yamato-4", "the-rise-of-rome-1", "imperium-romanum-2", "the-first-punic-war-3"),
}


def test_who_has_to_build_something_does_not_win_by_conquest() -> None:
    """The owner, 2026-12-27: "a mission that you are required to build something [...] shouldn't be winnable by"."""
    everything = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
    assert {name for name, original in everything.items() if must_build(original)} == BUILD


@pytest.mark.parametrize("name", [*sorted(BUILD), "the-rise-of-rome-3"])
def test_only_who_builds_nothing_wins_by_the_defeat_of_all(name: str) -> None:
    (mission,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    original = load(mission)
    scenario, numbers = laid_out(original)
    _ = end(scenario, original, numbers, name, switched_on())
    ways = _wins(scenario.trigger_manager.triggers)
    fallen = [way for way in ways if way and all(step.startswith("PLAYER_DEFEATED") for step in way)]
    assert ways
    assert bool(fallen) == (name not in BUILD)  # Marcellus needs ten Legions in Syracuse, and those are soldiers.


@pytest.mark.parametrize("mission", [*all_missions(KEPT)], ids=short_name)
def test_nothing_of_yours_waits_beside_a_town_of_nobody(mission: Mission) -> None:
    """In The Conquest of Crete a flag of yours did, so the town was yours in the first second.

    The owner, 2026-12-27: "you should only get the base when you get there".
    """
    original = changes.on_top_of(load(mission), short_name(mission))
    yours = {(int(thing.x), int(thing.y)) for thing in original.players[0].objects}
    for camp in camps(gaia(load(mission).neutral)[0]):
        if any(object_name(thing.kind) in BUILDINGS for thing in camp):
            around = {
                (int(thing.x) + across, int(thing.y) + down)
                for thing in camp
                for across in range(-BESIDE, BESIDE + 1)
                for down in range(-BESIDE, BESIDE + 1)
            }
            assert not yours & around


@pytest.mark.parametrize("mission", ["ascent-of-egypt-4", "glory-of-greece-5"])
def test_every_fishing_boat_looks_far_for_the_next_fish(mission: str) -> None:
    """The owner, 2026-12-27: "enable/fix the ability for fishing ships in RoR to automatically go to different fix"."""
    (found,) = (each for each in all_missions(KEPT) if short_name(each) == mission)
    original = load(found)
    scenario, numbers = laid_out(original)
    _ = end(scenario, original, numbers, mission, Comfort())
    looks = {
        (effect.source_player, effect.object_list_unit_id): effect.quantity
        for each in scenario.trigger_manager.triggers
        for effect in each.effects
        if effect.object_attributes == SEARCH_RADIUS
    }
    assert looks == {(player.number, boat): 30 for player in original.players for boat in (13, 15, 2171, 2174)}
