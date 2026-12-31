"""Writes the one match of the bench in which a person looks at what no script can read.

You play Britons with every borrowed effect of that kind. Franks are your ally, passive; Britons and Celts are the
enemy. The chat says numbers of you, the ally and the enemy before anything is given, after, and in the Castle Age.
It writes no proof.
"""

from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path

from AoE2ScenarioParser.datasets.object_support import Civilization  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.players import PlayerId  # pyright: ignore[reportMissingTypeStubs] it has none

from crucible.battle import POPULATION, population_of
from crucible.civs.load import Catalogue
from crucible.civs.official import ATTRIBUTES
from crucible.give.caps import capped
from crucible.give.commands import commands
from crucible.give.model import Change, Command
from crucible.give.scenario import add as add_commands
from crucible.give.take import effects_of
from crucible.give.team import shared
from scenarios.library import Scenario, blank, saved
from scenarios.rome import Seat, Spot, place, set_up

LOOKED = (
    "khitans/pastures",
    "khitans/ordo_cavalry",
    "khmer/no_building_requirements",
    "khmer/farm_dropoff",
    "mapuche/kill_gold",
    "mongols/nomads",
    "muisca/faith_regen",
    "saracens/bimaristan",
    "saxons/cheap_foot_soldiers",
    "saxons/shield_wall",
    "tupi/fallen_refund",
    "sicilians/early_donjon",
)
# Its limit shows only beside the free Serjeants, which nothing gives yet.
UNSEEABLE = ("sicilians/first_crusade",)
# Unique technologies with a part for the allies: each has lines of its own that read the ally.
TEAM_TRIED = ("berbers/kasbah", "mapuche/butalmapu")

TEAMS = (1, 1, 2, 2)
_CIVILIZATIONS = ("BRITONS", "FRANKS", "BRITONS", "CELTS")
GIVE_AT = 15  # seconds, so that the numbers from before can be read
_SAID_AT = (5, 30)  # seconds
_STOCK = 20000
_SIZE = 120
_TOWN_CENTER, _CASTLE, _ARCHERY_RANGE, _HOUSE = 109, 82, 87, 70
_THROWING_AXEMAN = 281
_VILLAGER, _MILITIA, _KNIGHT, _MONK = 83, 74, 38, 125
# What the chat says: whose number, of which player, unit and attribute.
READ = (
    ("Your Castle work rate", 1, _CASTLE, "work_rate"),
    ("Ally Castle work rate", 2, _CASTLE, "work_rate"),
    ("Enemy Castle work rate", 3, _CASTLE, "work_rate"),
    ("Ally Archery Range work rate", 2, _ARCHERY_RANGE, "work_rate"),
    ("Enemy ally Archery Range work rate", 4, _ARCHERY_RANGE, "work_rate"),
    ("Ally Throwing Axeman gold cost", 2, _THROWING_AXEMAN, "gold_cost"),
    ("Enemy Throwing Axeman gold cost", 3, _THROWING_AXEMAN, "gold_cost"),
    ("Your Knight sight", 1, _KNIGHT, "line_of_sight"),
    ("Enemy Briton Knight sight", 3, _KNIGHT, "line_of_sight"),
)
# The pieces that would take something away before it was seen without them.
_LATER = {"khitans/pastures": 2}  # The Farms of the Farm check stay until the Castle Age.
# What stands on the map: player, object, tiles from his corner, and how many in a row.
_PLACED = (
    (1, _TOWN_CENTER, (20, 20), 1),
    (1, _VILLAGER, (14, 28), 20),
    (1, _KNIGHT, (14, 31), 6),
    (1, _MILITIA, (14, 34), 10),
    (1, _MONK, (14, 37), 3),
    (1, _HOUSE, (30, 20), 1),
    (2, _TOWN_CENTER, (90, 20), 1),
    (2, _CASTLE, (100, 20), 1),
    (2, _ARCHERY_RANGE, (108, 20), 1),
    (3, _TOWN_CENTER, (90, 90), 1),
    (3, _MILITIA, (60, 60), 8),
    (3, _VILLAGER, (60, 64), 8),
    (4, _TOWN_CENTER, (20, 90), 1),
    (4, _CASTLE, (30, 90), 1),
    (4, _ARCHERY_RANGE, (40, 90), 1),
)


def _borrowed(catalogue: Catalogue, key: str) -> list[Command]:
    later = _LATER.get(key, 0)
    found = [
        command
        for effect in effects_of(catalogue.piece(key), "normal")
        if effect.do == "as_game" or effect.team
        for command in commands(catalogue, effect)
    ]
    return [replace(each, age=max(each.age, later)) if isinstance(each, Change) else each for each in found]


def gifts(catalogue: Catalogue) -> Mapping[int, list[Command]]:
    """Give the commands of each player of the match."""
    yours = [command for key in (*LOOKED, *TEAM_TRIED) for command in _borrowed(catalogue, key)]
    given = shared({1: capped(yours, player=True, population=POPULATION)}, TEAMS)
    # Again for the ally, as what is shared comes on top.
    return {n: capped(each, player=n == 1, population=population_of(n)) for n, each in given.items()}


def _say(name: str, waits: str, said: str) -> list[str]:
    lines = [f"rule crucibleSay{name}", "    active", "    minInterval 5", "{"]
    lines += [f"    if ({waits}) {{", "        return;", "    }"]
    for words, player, unit, attribute in READ:
        read = f"xsGetObjectAttribute({player}, {unit}, {ATTRIBUTES[attribute]})"
        lines.append(f'    xsChatData("{said}. {words}: " + {read});')
    return [*lines, "    xsDisableSelf();", "}"]


def chat() -> str:
    """Give the script that says the numbers: before the gifts, after them, and when you reach the Castle Age."""
    lines = _say("Before", f"xsGetGameTime() < {_SAID_AT[0]}", "Before")
    lines += _say("After", f"xsGetGameTime() < {_SAID_AT[1]}", "Start")
    lines += _say("Castle", "xsPlayerAttribute(1, cAttributeCurrentAge) < 2.0", "Castle Age")
    return "\n".join([*lines, ""])


def _field() -> Scenario:
    seats = [
        Seat(f"Player {n}", "", human=n == 1, without_ai=n != 1, food=_STOCK, wood=_STOCK, gold=_STOCK, stone=_STOCK)
        for n in range(1, len(TEAMS) + 1)
    ]
    scenario = blank()
    set_up(scenario, _SIZE, seats, [(1, 2), (3, 4)])
    # As in a battle: who is an ally is set before the match and does not change.
    scenario.option_manager.lock_teams = True
    scenario.option_manager.allow_players_choose_teams = False
    for number, civilization in enumerate(_CIVILIZATIONS, start=1):
        player = scenario.player_manager.players[PlayerId(number)]
        player.civilization = player.architecture_set = Civilization[civilization]
        player.allied_victory = True
    for number, kind, (x, y), count in _PLACED:
        for i in range(count):
            _ = place(scenario, number, kind, Spot(x + i, y))
    scenario.player_manager.players[PlayerId.ONE].initial_player_view_x = 20
    scenario.player_manager.players[PlayerId.ONE].initial_player_view_y = 26
    scenario.xs_manager.initialise_xs_trigger(insert_index=0)
    return scenario


def write(catalogue: Catalogue, path: Path) -> None:
    """Save the scenario."""
    scenario = _field()
    add_commands(scenario, gifts(catalogue), {1: (14, 40), 2: (90, 30)}, GIVE_AT)
    scenario.xs_manager.add_script(xs_string=chat())
    saved(scenario, path)
