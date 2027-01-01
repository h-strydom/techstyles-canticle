"""The battles of the past as History shows them, the latest first. The screens only lay them out."""

from datetime import date, datetime

from crucible.goals import GOALS
from crucible.maps.archetypes import ARCHETYPES
from crucible.melee import items
from crucible.melee.fought import Fought
from crucible.melee.save import Save
from crucible.screen import statistics
from crucible.screen.board import art
from crucible.screen.values import History, Mark, Past


def _day(played: str, today: date) -> str:
    """Say on which day it was, as near days are said. Nothing when it was not recorded."""
    try:
        day = datetime.fromisoformat(played).astimezone().date()
    except ValueError:
        return ""
    ago = (today - day).days
    if ago in (0, 1):
        return ("today", "yesterday")[ago]
    year = "" if day.year == today.year else f" {day.year}"
    return f"{day.day} {day:%b}{year}"


def _map(battle: Fought) -> str:
    """Give the name of the map, or nothing when it was not recorded."""
    found = ARCHETYPES.get(battle.taken.map)
    return found.name if found else ""


def down(battle: Fought) -> tuple[bool, ...]:
    """Say for each enemy whether he fell. In a battle that was won, all did."""
    told = battle.defeated
    return tuple(battle.won or (place < len(told) and told[place]) for place in range(len(battle.rolled.enemies)))


def _owed(battle: Fought) -> list[str]:
    """Say how many items the battle paid that are not drawn yet, when there are any."""
    count = sum(each.item is not None and not each.item.id for each in battle.paid)
    if not count:
        return []
    return ["An item to come" if count == 1 else f"{count} items to come"]


def _past(battle: Fought, today: date) -> Past:
    goal = GOALS[battle.rolled.goal].name
    length = "" if battle.length is None else f"{round(battle.length / 60)} min"
    about = (battle.rolled.difficulty.title(), goal, length, _day(battle.played, today))
    paid = {kind: sum(each.amount for each in battle.paid if each.kind == kind) for kind in ("glory", "shards")}
    known = items.by_name(items.load())
    found = [known[each.item.id].name for each in battle.paid if each.item and each.item.id in known]
    return Past(
        art=battle.taken.map,
        name=_map(battle) or "A battle",
        won=battle.won,
        about=" · ".join(each for each in about if each),
        marks=tuple(
            Mark(enemy.civ, art(enemy.civ), fell)
            for enemy, fell in zip(battle.rolled.enemies, down(battle), strict=True)
        ),
        glory=paid["glory"],
        shards=paid["shards"],
        items=", ".join(found + _owed(battle)),
    )


def history(save: Save, now: datetime) -> History:
    """Give what History shows of this save at this time."""
    battles = save.battles[::-1]
    # The save counts every battle. Those from before the records are in its totals only.
    won = max(save.won, sum(each.won for each in battles))
    played = max(save.won + save.lost, len(battles))
    numbered = sum(bool(each.players) for each in battles)
    return History(
        won=f"{won} of {played} won",
        kept="" if numbered == played else f"{numbered} with their numbers kept",
        battles=tuple(_past(each, now.date()) for each in battles),
        statistics=statistics.statistics(save.battles, _map, won, played),
    )
