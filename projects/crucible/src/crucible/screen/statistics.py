"""What the battles of the past add up to. A number that no battle recorded is left out, and never shown as 0."""

from collections import Counter
from collections.abc import Callable, Mapping, Sequence

from crucible.melee.fought import Fought
from crucible.melee.prices import DIFFICULTIES
from crucible.screen.board import art
from crucible.screen.values import Figure, Group

Place = Callable[[Fought], str]  # the name of the map of a battle, or nothing
_WORDS = ("no", "one", "two", "three", "four", "five", "six", "seven")
_RESOURCES = ("food_gathered", "wood_gathered", "stone_gathered", "gold_gathered")
HOUR = 3600
WHOLE = 100  # percent of a map


def _yours(battle: Fought, *names: str) -> int | None:
    """Give your numbers of these names added up, or nothing where one of them was not recorded."""
    numbers: Mapping[str, int] = battle.players[0].numbers if battle.players else {}
    return sum(numbers[name] for name in names) if all(name in numbers for name in names) else None


def _found(battles: Sequence[Fought], *names: str) -> list[tuple[int, Fought]]:
    return [(value, each) for each in battles if (value := _yours(each, *names)) is not None]


def _time(seconds: int) -> str:
    return f"{seconds / HOUR:.1f} h" if seconds >= HOUR else _minutes(seconds)


def _minutes(seconds: int) -> str:
    return f"{round(seconds / 60)} min"


def _clock(seconds: int) -> str:
    return f"{seconds // 60}:{seconds % 60:02}"


def _on(place: Place, battle: Fought, before: str = "") -> str:
    """Say where it was, behind what else there is to say of it."""
    name = place(battle)
    return ", ".join(each for each in (before, f"on {name}" if name else "") if each)


def _none(name: str, *, known: bool = True, said: str = "none yet") -> Figure:
    """Give a figure without a value: known to be none, or else not recorded."""
    return Figure(name, "", said if known else "")


def _sum(name: str, battles: Sequence[Fought], *counts: str, best: str = "") -> Figure:
    found = _found(battles, *counts)
    note = f"{best}: {max(value for value, _ in found):,}" if found and best else ""
    return Figure(name, f"{sum(value for value, _ in found):,}" if found else "", note)


def _streak(battles: Sequence[Fought]) -> int:
    best = now = 0
    for each in battles:
        now = now + 1 if each.won else 0
        best = max(best, now)
    return best


def _battles(battles: Sequence[Fought], won: int, played: int) -> Group:
    lengths = [each.length for each in battles if each.length is not None]
    average = f"{_time(sum(lengths) // len(lengths))} on average" if lengths else ""
    civs = Counter(each.taken.civ for each in battles if each.taken.civ).most_common(1)
    # One battle counts once for a civilization, however many of it stood.
    stood = Counter(
        civ
        for each in battles
        if not each.won
        for civ in dict.fromkeys(
            enemy.civ
            for place, enemy in enumerate(each.rolled.enemies)
            if not (place < len(each.defeated) and each.defeated[place])
        )
    ).most_common(1)
    favourite = civs[0] if civs else ("", 0)
    nemesis = stood[0] if stood else ("", 0)
    times = "once" if nemesis[1] == 1 else f"{nemesis[1]} times"
    return Group(
        "Battles",
        (
            Figure("Battles won", str(won), f"of {played} played"),
            Figure("Best streak", str(_streak(battles)), "wins in a row"),
            Figure("Time in battle", _time(sum(lengths)) if lengths else "", average),
            Figure(
                "Favourite", favourite[0], _count(favourite[1], "battle") if favourite[0] else "", art(favourite[0])
            ),
            Figure("Nemesis", nemesis[0], f"beat you {times}", art(nemesis[0])) if nemesis[0] else _none("Nemesis"),
        ),
    )


def _count(number: int, what: str) -> str:
    return f"{number} {what}{'' if number == 1 else 's'}"


def _enemies(battle: Fought) -> Sequence[dict[str, int]]:
    """Give the numbers of each enemy: the players behind you and your ally."""
    return [dict(each.numbers) for each in battle.players[1 + bool(battle.rolled.ally) :]]


def _war(battles: Sequence[Fought], place: Place) -> Group:
    lost = [value for value, each in _found(battles, "units_lost") if each.won]
    fewest = f"fewest in a win: {min(lost):,}" if lost else ""
    met = sum(len(each.rolled.enemies) for each in battles)
    beaten = sum(len(each.rolled.enemies) if each.won else sum(each.defeated) for each in battles)
    kings = [enemy for each in battles for enemy in _enemies(each) if enemy.get("most_kings", 0) > 0]
    fallen = sum("second_of_losing_every_king" in each for each in kings)
    army = max(_found(battles, "most_military"), key=lambda each: each[0], default=None)
    return Group(
        "War",
        (
            _sum("Kills", battles, "kills", best="best battle"),
            Figure("Units lost", _sum("", battles, "units_lost").value, fewest),
            _sum("Buildings razed", battles, "razings", best="best battle"),
            Figure("Enemies beaten", f"{beaten:,}", f"of {met:,} met"),
            Figure("Enemy Kings fallen", f"{fallen:,}" if kings else "", ""),
            Figure("Biggest army", f"{army[0]:,}" if army else "", _on(place, army[1]) if army else ""),
        ),
    )


def _realm(battles: Sequence[Fought]) -> Group:
    villagers = _found(battles, "most_villagers")
    most = f"most at once: {max(value for value, _ in villagers):,}" if villagers else ""
    explored = _found(battles, "explored")
    share = f"{round(sum(value for value, _ in explored) / len(explored))}%" if explored else ""
    whole = sum(value >= WHOLE for value, _ in explored)
    idle = _found(battles, "villager_idle_seconds")
    return Group(
        "Realm",
        (
            _sum("Gathered", battles, *_RESOURCES, best="best battle"),
            Figure("Villagers made", _sum("", battles, "villagers_created").value, most),
            _sum("Technologies", battles, "technologies"),
            _sum("Relics", battles, "most_relics"),
            Figure("Map explored", share, f"{_count(whole, 'whole map')} uncovered" if explored else ""),
            Figure(
                "Idle villagers",
                _time(sum(value for value, _ in idle)) if idle else "",
                "added together" if idle else "",
            ),
        ),
    )


def _earliest(name: str, battles: Sequence[Fought], count: str, place: Place) -> Figure:
    first = min(_found(battles, count), key=lambda each: each[0], default=None)
    if first is None:
        # An age that was not reached is left out of numbers that hold all else.
        return _none(name, known=bool(_found(battles, "kills")), said="not reached")
    return Figure(name, _clock(first[0]), _on(place, first[1], "earliest"))


def _quickest(wins: Sequence[Fought], place: Place) -> Figure:
    timed = [each for each in wins if each.length is not None]
    if not timed:
        return _none("Quickest win", known=not wins)
    found = min(timed, key=lambda each: each.length or 0)
    enemies = found.rolled.enemies
    many = len(enemies) > 2  # noqa: PLR2004 more than can be named
    against = f"{len(enemies)} enemies" if many else " and ".join(each.civ for each in enemies)
    note = " ".join(each for each in (place(found), f"against {against}") if each)
    return Figure("Quickest win", _minutes(found.length or 0), note)


def _hardest(wins: Sequence[Fought], place: Place) -> Figure:
    if not wins:
        return _none("Hardest win")
    found = max(wins, key=lambda each: DIFFICULTIES.index(each.rolled.difficulty))
    curses = sum(len(each.curses) for each in found.rolled.enemies)
    cursed = f"{_WORDS[curses] if curses < len(_WORDS) else curses} {'curse' if curses == 1 else 'curses'}"
    return Figure("Hardest win", found.rolled.difficulty.title(), _on(place, found, cursed))


def _crowd(wins: Sequence[Fought], place: Place) -> Figure:
    if not wins:
        return _none("Most beaten at once")
    found = max(wins, key=lambda each: len(each.rolled.enemies))
    return Figure("Most beaten at once", str(len(found.rolled.enemies)), _on(place, found))


def _records(battles: Sequence[Fought], place: Place) -> Group:
    wins = [each for each in battles if each.won]
    longest = max(
        (each for each in battles if each.length is not None), key=lambda each: each.length or 0, default=None
    )
    return Group(
        "Records",
        (
            _quickest(wins, place),
            Figure(
                "Longest battle",
                _minutes(longest.length or 0) if longest else "",
                _on(place, longest) if longest else "",
            ),
            _earliest("Castle Age", battles, "second_of_castle_age", place),
            _earliest("Imperial Age", battles, "second_of_imperial_age", place),
            _crowd(wins, place),
            _hardest(wins, place),
        ),
    )


def statistics(battles: Sequence[Fought], place: Place, won: int, played: int) -> tuple[Group, ...]:
    """Give the figures of these battles, the oldest first, or none for no battle.

    `won` and `played` are the totals of the save, which also count battles from before the records.
    """
    if not battles:
        return ()
    return (_battles(battles, won, played), _war(battles, place), _realm(battles), _records(battles, place))
