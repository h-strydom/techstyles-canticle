"""Starts a scenario for Return of Rome, which has the same form of file as AoE2 DE with other marks in it."""

from collections.abc import Sequence
from dataclasses import dataclass

from AoE2ScenarioParser.datasets.scenario_variant import (  # pyright: ignore[reportMissingTypeStubs] it has none
    ScenarioVariant,
)
from AoE2ScenarioParser.datasets.trigger_lists import (  # pyright: ignore[reportMissingTypeStubs] it has none
    DiplomacyState,
    VictoryCondition,
)

from scenarios.library import Scenario, blank

DATA_SETS = (11,)  # F-0003: what the editor of Return of Rome writes. Saved games need it.
UNNAMED = bytes(9)  # F-0002: with a 1 in front, a mission ended when the last enemy was defeated.
# "All conditions" with no condition may count as won, so there is one that nobody reaches: this many ruins. The owner's
# older missions used artifacts for it, but a map may need their count to show a number on the screen.
NEVER_REACHED = 10
PLAYERS = 8
COLOURS = ("blue", "red", "green", "yellow", "cyan", "purple", "grey", "orange")  # As the file counts them.
FIRST_AGE = 2  # The file counts the ages from here: 2 is the Stone Age, 5 the Iron Age.


@dataclass(frozen=True)
class Seat:
    """A player, and what he starts with. A computer player needs the text of an AI script of ours.

    The civilization is a name of the game's data for Return of Rome, such as `HITTITE-CIV`.
    """

    name: str
    civilization: str
    human: bool = False
    food: int = 0
    wood: int = 0
    gold: int = 0
    stone: int = 0
    script: str = ""
    without_ai: bool = False  # A computer player whom nobody plays, not even the game.
    age: int = 0  # 0 is the Stone Age.
    population: int = 200  # The most that he can have.
    without_buildings: tuple[int, ...] = ()
    without_technologies: tuple[int, ...] = ()
    without_units: tuple[int, ...] = ()


@dataclass(frozen=True)
class Spot:
    """A place on the map in tiles, with its height and the direction that an object there looks."""

    x: float
    y: float
    z: float = 0
    rotation: float = 0


def for_rome(size: int, seats: Sequence[Seat], friends: Sequence[tuple[int, int]] = ()) -> Scenario:
    """Make an empty scenario of grass for Return of Rome, in which only triggers end the mission.

    Players are numbered from 1, in the order of their seats. All are enemies except for the pairs of friends.

    Raises:
        ValueError: there are no seats, or more than the game has, or a computer player has no script.
    """
    if not 1 <= len(seats) <= PLAYERS:
        raise ValueError(f"A scenario has 1 to {PLAYERS} players, and not {len(seats)}.")
    if any(not (seat.human or seat.script or seat.without_ai) for seat in seats):
        raise ValueError("A computer player needs a script, or the game gives him its own.")
    scenario = blank()
    header = scenario.sections["FileHeader"]
    header.unknown_value_2 = ScenarioVariant.ROR.value
    header.unknown_numbers = list(DATA_SETS)
    header.amount_of_unknown_numbers = len(DATA_SETS)
    scenario.sections["DataHeader"].unknown = UNNAMED
    scenario.variant = ScenarioVariant.ROR
    set_up(scenario, size, seats, friends)
    return scenario


def set_up(scenario: Scenario, size: int, seats: Sequence[Seat], friends: Sequence[tuple[int, int]] = ()) -> None:
    """Give an empty scenario its map size, its players and a victory that only triggers give.

    This part is the same for AoE2 DE and Return of Rome. For AoE2 DE, leave the civilization of a seat empty to keep
    the one of the empty scenario.
    """
    scenario.map_manager.map_size = size
    scenario.option_manager.victory_condition = VictoryCondition.CUSTOM
    scenario.option_manager.victory_custom_conditions_required = True
    scenario.sections["GlobalVictory"].conquest_required = 0
    scenario.sections["GlobalVictory"].ruins = NEVER_REACHED
    scenario.player_manager.active_players = len(seats)
    _ = scenario.unit_manager.get_new_reference_id()  # Not 0, because an empty field of a trigger may hold it.
    for number, seat in enumerate(seats, start=1):
        _sit(scenario, number, seat)
    for number in range(1, len(seats) + 1):
        for other in range(1, len(seats) + 1):
            if number != other:
                friendly = (number, other) in friends or (other, number) in friends
                stance = DiplomacyState.ALLY if friendly else DiplomacyState.ENEMY
                scenario.player_manager.players[number].set_player_diplomacy(other, stance)


def _sit(scenario: Scenario, number: int, seat: Seat) -> None:
    player = scenario.player_manager.players[number]
    player.tribe_name = seat.name
    if seat.civilization:
        player.civilization = seat.civilization
        player.architecture_set = seat.civilization
    player.human = seat.human
    player.food, player.wood, player.gold, player.stone = seat.food, seat.wood, seat.gold, seat.stone
    player.starting_age = FIRST_AGE + seat.age
    player.population_cap = seat.population
    player.disabled_buildings = list(seat.without_buildings)
    player.disabled_units = list(seat.without_units)
    player.disabled_techs = list(seat.without_technologies)
    if seat.without_ai:
        player.set_none_ai()
    elif seat.script:
        give_script(scenario, number, seat.name, seat.script)


def give_script(scenario: Scenario, player: int, name: str, script: str) -> None:
    """Give a computer player the text of an AI script, also in the place of the one that he has."""
    # The game finds a script by its name, so two players of one name would both run the same one.
    scenario.player_manager.players[player].set_custom_ai(f"{name} {player}", ai_script=script)


def count_wonders(scenario: Scenario) -> None:
    """Let the game itself count a Wonder that stands, with its banner. Triggers can still end the match.

    Seen in Return of Rome on 2026-12-27: it also counts one that stands from the start, for 300 years of 5 seconds. To
    defeat everybody did not win, as long as `conquest_required` is 0.
    """
    scenario.option_manager.victory_condition = VictoryCondition.STANDARD


def set_stance(scenario: Scenario, player: int, other: int, stance: int) -> None:
    """Say how one player sees another: 0 is ally, 1 neutral and 3 enemy. The other may see it in another way."""
    scenario.player_manager.players[player].set_player_diplomacy(other, DiplomacyState(stance))


def set_colour(scenario: Scenario, player: int, colour: str) -> None:
    """Give a player one of the colours that players know: grey belongs to nobody."""
    scenario.player_manager.players[player].color = COLOURS.index(colour)


def lay(scenario: Scenario, terrain: Sequence[int], heights: Sequence[int]) -> None:
    """Give every tile its terrain and height, row by row from (0, 0).

    Raises:
        ValueError: there are more or fewer values than tiles.
    """
    for tile, kind, height in zip(scenario.map_manager.terrain, terrain, heights, strict=True):
        tile.terrain_id = kind
        tile.elevation = height


def place(scenario: Scenario, player: int, kind: int, spot: Spot) -> int:
    """Put an object on the map, and return its number for triggers. Player 0 is nobody."""
    unit = scenario.unit_manager.add_unit(
        player=player, unit_const=kind, x=spot.x, y=spot.y, z=spot.z, rotation=spot.rotation
    )
    return unit.reference_id
