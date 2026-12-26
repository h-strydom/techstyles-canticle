"""Turns an original mission into a scenario of Return of Rome: map, objects, players and how it ends.

Each opponent carries the script that opponents.py writes for him.
"""

from collections.abc import Mapping
from itertools import takewhile
from pathlib import Path

from ror_missions import changes
from ror_missions.campaigns import Mission
from ror_missions.comfort import Comfort
from ror_missions.conversion import civilization, left_out, new_direction, new_object, new_terrain, switched
from ror_missions.cursor import UnreadableError
from ror_missions.documents import campaign_slug
from ror_missions.ending import end
from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.originals import AGES, MESSAGES, Original, Player, colour_in_rome
from scenarios.library import FOREVER, Scenario, blank, new_trigger, saved
from scenarios.rome import Seat, Spot, for_rome, lay, place, set_colour, set_stance

ENDING = ".aoe2scenario"


def diplomacy_hint(original: Original, mission: str) -> str:
    """Say how a war begins with those who wait for it, or nothing when nobody does.

    The hint is ours: the original never speaks of the window, because there you attack a neutral player as he is.
    """
    names = " or ".join(f"the {original.players[number - 1].name}" for number in changes.wakes(mission))
    return f"To go to war with {names}, open Diplomacy and set them to Neutral or Enemy." if names else ""


def short_name(mission: Mission) -> str:
    """Return a name such as `reign-of-the-hittites-1`. Our lists use it, and it begins like the folder of its rules."""
    return f"{campaign_slug(mission.campaign)}-{mission.number}"


def _seat(player: Player, runs: str) -> Seat:
    return Seat(
        name=player.name,
        civilization=civilization(player.civilization),
        human=player.plays,
        food=player.food,
        wood=player.wood,
        gold=player.gold,
        stone=player.stone,
        script="" if player.plays else runs,
        age=AGES.index(player.age),
        population=player.population,
        without_buildings=switched(player.switched_off, "buildings"),
        without_technologies=switched(player.switched_off, "technologies"),
    )


def _set_stances(scenario: Scenario, players: tuple[Player, ...]) -> None:
    for player in players:
        for other in players:
            if other is not player:
                set_stance(scenario, player.number, other.number, player.stances[other.number - 1])


def laid_out(original: Original, mission: str = "") -> tuple[Scenario, dict[int, int]]:
    """Make the scenario, and say which number each object of the original has in it.

    Opponents whom opponents.json does not name stand still.

    Raises:
        UnreadableError: the mission has something that the tables do not know, or a map that is not a square.
    """
    size = original.width
    if size != original.height:
        raise UnreadableError(f"The map is {size} by {original.height}, and Return of Rome needs a square.")
    if [player.number for player in original.players] != list(range(1, len(original.players) + 1)):
        raise UnreadableError("There is a gap between the players.")
    scenario = for_rome(
        size, [_seat(player, script_for(original, mission, player.number)) for player in original.players]
    )
    _set_stances(scenario, original.players)
    for player in original.players:
        set_colour(scenario, player.number, colour_in_rome(player, original.players))
        scenario.player_manager.players[player.number].allied_victory = player.wins_with_allies
    ground = bytes(new_terrain(kind) for kind in original.terrain)
    lay(scenario, ground, original.heights)
    numbers: dict[int, int] = {}
    twice: set[int] = set()
    owners = [(0, original.neutral), *((player.number, player.objects) for player in original.players)]
    for owner, things in owners:
        for thing in things:
            if not left_out(thing.kind):
                spot = Spot(thing.x, thing.y, thing.z, new_direction(thing.kind, thing.rotation, (thing.x, thing.y)))
                twice.update({thing.id} & numbers.keys())
                numbers[thing.id] = place(scenario, owner, new_object(thing.kind), spot)
    named = {each for player in original.players for goal in player.conditions for each in (goal.moved, goal.target)}
    if named & twice:
        raise UnreadableError("A condition names an object whose number stands twice.")
    return scenario, numbers


def wanted(original: Original, mission: str, comfort: Comfort) -> Original:
    """Give the mission as we want it in Return of Rome, with what the game and the owner's rules change."""
    return comfort.on_top_of(changes.on_top_of(original, mission), mission)


def triggers_of(original: Original, mission: str, comfort: Comfort, texts: Mapping[int, str] | None = None) -> int:
    """Count the triggers that say how a mission ends, and the one that shows its goals."""
    scenario = blank()
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    end(scenario, original, {thing.id: thing.id for thing in things}, mission, comfort)
    _tell(scenario, original, texts or {}, mission)
    return len(scenario.trigger_manager.triggers)


def goals_in(text: str) -> str:
    """Take the goals out of the text that opens a mission: the line that names them, and the points below it."""
    first, *below = [line.strip() for line in text.partition("Objective")[2].partition(":")[2].splitlines()] or [""]
    points = takewhile(lambda line: not line or line.startswith("•"), below)
    return "\n".join(line for line in (first, *points) if line)


def goals_shown(goals: str) -> str:
    """Give the goals the marks of the game, without a change of their words (texts.md).

    The game shows `+ ` at the start of an objective as the mark of a goal that is needed to win. Further down it shows
    what stands there. The points of the original below a goal become `- `. Where the points are the goals themselves,
    each of them gets `+ `.
    """
    lines = goals.split("\n")
    mark = "+ " if lines[0].startswith("•") else "- "
    first, *below = [line.removeprefix("•").strip() for line in lines]
    return "\n".join([f"+ {first}", *(f"{mark}{line}" for line in below)])


def _show(scenario: Scenario, goals: str) -> None:
    """Show the goals on the screen. Without this, the window for them opens with the general settings of the game."""
    shown = new_trigger(scenario, "the goals of the mission")
    shown.description = shown.short_description = goals
    shown.display_on_screen = shown.display_as_objective = True
    _ = shown.new_condition.timer(timer=FOREVER)  # Without a condition it would be done at once.


def _tell(scenario: Scenario, original: Original, texts: Mapping[int, str], mission: str) -> None:
    """Give the scenario the original's texts: what to do, hints, victory, defeat and history."""
    said = [texts.get(number, "") for number in original.messages]
    if len(said) == MESSAGES:
        told = scenario.message_manager
        told.instructions, told.hints, told.victory, told.loss, told.history = said
        told.hints = "\n".join(line for line in (told.hints, diplomacy_hint(original, mission)) if line)
        if goals := goals_in(said[0]):
            _show(scenario, goals_shown(goals))


def outside_repositories(target: Path, holds: str = "A finished mission holds a map of Microsoft") -> None:
    """Refuse a place in a repository for a file that holds something of the game.

    Raises:
        UnreadableError: the place lies in a repository.
    """
    if any((parent / ".git").exists() for parent in target.resolve().parents):
        raise UnreadableError(f"{holds}, so it may not lie in a repository.")


def convert(mission: Mission, folder: Path, comfort: Comfort, texts: Mapping[int, str] | None = None) -> Path:
    """Save the scenario of a mission in a folder outside every repository, and return its path.

    Raises:
        FileExistsError: the file is there already.
        UnreadableError: the mission cannot be converted, or the folder lies in a repository.
    """
    target = folder.resolve() / f"{short_name(mission)}{ENDING}"
    outside_repositories(target)
    if target.exists():
        raise FileExistsError(f"{target} exists already.")
    original, name = load(mission), short_name(mission)
    scenario, numbers = laid_out(wanted(original, name, comfort), name)
    end(scenario, original, numbers, name, comfort)
    _tell(scenario, original, texts or {}, name)
    folder.mkdir(parents=True, exist_ok=True)
    saved(scenario, target)
    return target
