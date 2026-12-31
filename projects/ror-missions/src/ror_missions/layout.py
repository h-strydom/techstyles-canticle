"""Turns an original mission into a scenario of Return of Rome: map, objects, players and how it ends.

Each opponent carries the script that opponents.py writes for him.
"""

from collections.abc import Callable, Mapping
from pathlib import Path

from ror_missions import changes, gives_up, our_words, stranded
from ror_missions.campaigns import Mission
from ror_missions.comfort import Comfort
from ror_missions.conversion import civilization, left_out, new_object, new_terrain, switched
from ror_missions.cursor import UnreadableError
from ror_missions.documents import campaign_slug
from ror_missions.ending import Reader, end
from ror_missions.goals import you
from ror_missions.grid import on_grid
from ror_missions.ground import without_spots_of_road
from ror_missions.kept import load
from ror_missions.news import version
from ror_missions.objectives import points, write
from ror_missions.opponents import script_for
from ror_missions.opposite import refuse_unheeded
from ror_missions.originals import AGES, MESSAGES, Object, Original, Player, colour_in_rome
from ror_missions.rocks import direction, looks
from ror_missions.start import in_order, look_at
from ror_missions.undergrowth import left_bare
from scenarios.library import Scenario, blank, new_trigger, saved
from scenarios.rome import Seat, Spot, count_wonders, for_rome, lay, place, set_colour, set_stance

ENDING = ".aoe2scenario"


def diplomacy_hint(original: Original, mission: str) -> str:
    """Say how a war begins with an ally who asks for tribute, or nothing when nobody does.

    The hint is ours: the original never speaks of the window, because there you attack a neutral player as he is.
    """
    asks = changes.tribute(mission)
    if not asks:
        return ""
    name = original.players[asks["player"] - 1].name
    return f"To go to war with the {name}, open Diplomacy and set them to Neutral or Enemy."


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
        without_units=switched(player.switched_off, "units"),
    )


def _set_stances(scenario: Scenario, players: tuple[Player, ...]) -> None:
    for player in players:
        for other in players:
            if other is not player:
                set_stance(scenario, player.number, other.number, player.stances[other.number - 1])


def _place_all(
    scenario: Scenario, original: Original, owners: list[tuple[int, tuple[Object, ...]]]
) -> tuple[dict[int, int], set[int]]:
    """Place what comes over. Give the new number of each object, and the numbers of the original that stand twice."""
    numbers: dict[int, int] = {}
    shown = looks(thing for _, things in owners for thing in things)
    bare, twice = left_bare(original), set[int]()
    for owner, things in owners:
        for at, thing in enumerate(things):
            if not owner and at in bare:
                _ = scenario.unit_manager.get_new_reference_id()  # So every other object keeps its number.
            elif not left_out(thing.kind):
                kind = new_object(thing.kind)
                spot = Spot(*on_grid(kind, thing.x, thing.y), thing.z, direction(thing, shown))
                twice.update({thing.id} & numbers.keys())
                numbers[thing.id] = place(scenario, owner, kind, spot)
    return numbers, twice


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
    scenario.option_manager.lock_teams = changes.tribute(mission) is None  # Or an ally could be cheated.
    for player in original.players:
        set_colour(scenario, player.number, colour_in_rome(player, original.players))
        scenario.player_manager.players[player.number].allied_victory = player.wins_with_allies
    ground = bytes(new_terrain(kind) for kind in without_spots_of_road(original.terrain, size))
    lay(scenario, ground, original.heights)
    owners = [(0, original.neutral)]
    for player in original.players:
        owners.append((player.number, in_order(player) if player.plays else player.objects))
        if player.plays:
            look_at(scenario, player)
    numbers, twice = _place_all(scenario, original, owners)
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
    asked = wanted(original, mission, comfort)  # With what we added, which a trigger may name.
    things = [*asked.neutral, *(thing for player in asked.players for thing in player.objects)]
    reader = end(scenario, original, {thing.id: thing.id for thing in things}, mission, comfort)
    gives_up.tell(scenario, asked, mission)
    _tell(scenario, original, texts or {}, mission, reader)
    return len(scenario.trigger_manager.triggers)


SAID_FIRST = 25  # Seconds. What a mission says at its start stands for 20 in the same place.


def _tell(scenario: Scenario, original: Original, texts: Mapping[int, str], mission: str, reader: Reader) -> None:
    """Give the scenario the original's texts: what to do, hints, victory, defeat and history."""
    said = [texts.get(number, "") for number in original.messages]
    if len(said) == MESSAGES:
        told = scenario.message_manager
        told.instructions, told.hints, told.victory, told.loss, told.history = said
        first = "\n".join(points(mission, said[0]))
        now = f"Version {number}" if (number := version()) else ""
        ours = [each for each in (*our_words.hints(mission), diplomacy_hint(original, mission)) if each]
        parts = (first, told.hints, *our_words.numbered(told.hints, ours), now)
        told.hints = "\n".join(line for line in parts if line)
        write(scenario, reader, original, mission, said[0])
        if said[0]:  # Without the original's words there is nothing to say ours beside.
            our_words.write(scenario, reader, original, mission)
            stranded.write(scenario, reader, original, mission)
        if now:  # So that a report names the version that was really played.
            shown = new_trigger(scenario, "Says the version")
            _ = shown.new_condition.timer(timer=SAID_FIRST)
            _ = shown.new_effect.display_instructions(source_player=you(original).number, display_time=10, message=now)


def outside_repositories(target: Path, holds: str = "A finished mission holds a map of Microsoft") -> None:
    """Refuse a place in a repository for a file that holds something of the game.

    Raises:
        UnreadableError: the place lies in a repository.
    """
    if any((parent / ".git").exists() for parent in target.resolve().parents):
        raise UnreadableError(f"{holds}, so it may not lie in a repository.")


def convert(
    mission: Mission,
    folder: Path,
    comfort: Comfort,
    texts: Mapping[int, str] | None = None,
    last: Callable[[Scenario], None] | None = None,
) -> Path:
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
    asked = wanted(original, name, comfort)
    scenario, numbers = laid_out(asked, name)
    if changes.counts_wonders_itself(name):
        count_wonders(scenario)
    reader = end(scenario, original, numbers, name, comfort)
    gives_up.tell(scenario, asked, name)  # Of the same players as his script, whom we may have made enemies.
    _tell(scenario, original, texts or {}, name, reader)
    folder.mkdir(parents=True, exist_ok=True)
    if last:  # A test that looks at the mission in another way (sight_ways.py).
        last(scenario)
    refuse_unheeded(scenario)
    saved(scenario, target)
    return target
