"""Turns an original mission into a scenario of Return of Rome: map, objects and players.

Nothing in it acts yet. Every computer player carries our script that gives no order, and only the marks of
`scenarios.rome` say how the mission ends.
"""

import re
from pathlib import Path

from ror_missions.campaigns import Mission
from ror_missions.comfort import Comfort
from ror_missions.conversion import civilization, left_out, new_object, new_terrain, switched
from ror_missions.cursor import UnreadableError
from ror_missions.originals import AGES, Original, Player, read
from ror_missions.our_scripts import script
from scenarios.library import Scenario, saved
from scenarios.rome import Seat, Spot, for_rome, lay, place, set_stance

ENDING = ".aoe2scenario"


def short_name(mission: Mission) -> str:
    """Return a name such as `reign-of-the-hittites-1`."""
    campaign = re.sub(r"[^a-z0-9]+", "-", mission.campaign.casefold()).strip("-")
    return f"{campaign}-{mission.number}"


def _seat(player: Player) -> Seat:
    return Seat(
        name=player.name,
        civilization=civilization(player.civilization),
        human=player.plays,
        food=player.food,
        wood=player.wood,
        gold=player.gold,
        stone=player.stone,
        script="" if player.plays else script("still"),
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


def laid_out(original: Original) -> tuple[Scenario, dict[int, int]]:
    """Make the scenario, and say which number each object of the original has in it.

    Raises:
        UnreadableError: the mission has something that the tables do not know, or a map that is not a square.
    """
    size = original.width
    if size != original.height:
        raise UnreadableError(f"The map is {size} by {original.height}, and Return of Rome needs a square.")
    if [player.number for player in original.players] != list(range(1, len(original.players) + 1)):
        raise UnreadableError("There is a gap between the players.")
    scenario = for_rome(size, [_seat(player) for player in original.players])
    _set_stances(scenario, original.players)
    ground = bytes(new_terrain(kind) for kind in original.terrain)
    lay(scenario, ground, original.heights)
    numbers: dict[int, int] = {}
    twice: set[int] = set()
    owners = [(0, original.neutral), *((player.number, player.objects) for player in original.players)]
    for owner, things in owners:
        for thing in things:
            if not left_out(thing.kind):
                spot = Spot(thing.x, thing.y, thing.z, thing.rotation)
                twice.update({thing.id} & numbers.keys())
                numbers[thing.id] = place(scenario, owner, new_object(thing.kind), spot)
    named = {each for player in original.players for goal in player.conditions for each in (goal.moved, goal.target)}
    if named & twice:
        raise UnreadableError("A condition names an object whose number stands twice.")
    return scenario, numbers


def convert(mission: Mission, folder: Path, comfort: Comfort) -> Path:
    """Save the scenario of a mission in a folder outside every repository, and return its path.

    Raises:
        FileExistsError: the file is there already.
        UnreadableError: the mission cannot be converted, or the folder lies in a repository.
    """
    target = folder.resolve() / f"{short_name(mission)}{ENDING}"
    if any((parent / ".git").exists() for parent in target.parents):
        raise UnreadableError("A finished mission holds a map of Microsoft, so it may not lie in a repository.")
    if target.exists():
        raise FileExistsError(f"{target} exists already.")
    scenario, _ = laid_out(comfort.on_top_of(read(mission.content), short_name(mission)))
    folder.mkdir(parents=True, exist_ok=True)
    saved(scenario, target)
    return target
