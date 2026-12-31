"""The Crown upgrades of a run as its page offers them: what can be used now, and on what."""

from collections.abc import Callable, Sequence

from crucible.melee.roll import NothingToOfferError
from crucible.melee.save import Save
from crucible.melee.yours import yours
from crucible.run import crown
from crucible.run.model import Run
from crucible.run.picks import boons, offerable_now
from crucible.run.rules import Rules
from crucible.run.titles import titles
from crucible.screen.run_values import RunChoice, RunCrown

_NAMES = {
    "swaps": "Swap a map",
    "retheme": "A new theme",
    "strikes": "Strike a curse",
    "bans": "Ban a boon",
    "first_boon": "A boon before battle I",
    "all_in": "All In: x2 pay, one difficulty higher",
}


def _boon(name: str, fallback: str) -> str:
    title = titles().get(name)
    return f"{title.title}: {fallback}" if title else fallback


def _choices(run: Run, rules: Rules, name: str, numerals: Sequence[str]) -> list[RunChoice]:
    battles = [f"Battle {numerals[place]}" for place in range(len(run.battles))]
    if name == "swaps":
        return [RunChoice(str(place), battles[place]) for place in range(len(run.battles))]
    if name == "retheme":
        return [RunChoice("", "Roll another theme")]
    if name == "strikes":
        curses = {c.id: c.name for battle in run.battles for enemy in battle.enemies for c in enemy.curses}
        return [RunChoice(key, text) for key, text in curses.items()]
    if name == "bans":
        return [RunChoice(each.id, _boon(each.id, each.name)) for each in boons(rules) if each.id not in run.banned]
    if name == "first_boon":
        mine = yours(run.mixing, rules.stock)
        found = offerable_now(rules, run, mine)
        return [RunChoice(each.id, _boon(each.id, each.name)) for each in found]
    later = [place for place in range(run.stage, len(run.battles)) if not (place == run.stage and run.mark)]
    return [RunChoice(str(place), battles[place]) for place in later]


def _left(run: Run, rules: Rules, name: str) -> int:
    """Count how often the upgrade can still be used."""
    allowed = rules.run.allowed(run.upgrades, name)
    used = {"swaps": run.swaps, "retheme": run.rethemes, "strikes": len(run.struck), "bans": len(run.banned)}
    if name == "first_boon":
        return allowed  # the pick can be changed until the run is started
    if name == "all_in":
        # It can be moved to another battle until the one that it names is played.
        return 0 if run.all_in and run.all_in <= run.stage else allowed
    return allowed - used[name]


def actions(run: Run, rules: Rules, numerals: Sequence[str]) -> tuple[RunCrown, ...]:
    """Give what can be used on this run now. All but All In end when the run is started."""
    found: list[RunCrown] = []
    for name, said in _NAMES.items():
        if (run.started and name != "all_in") or (left := _left(run, rules, name)) <= 0:
            continue
        if choices := _choices(run, rules, name, numerals):
            found.append(RunCrown(name, said, left, tuple(choices)))
    return tuple(found)


def use(save: Save, rules: Rules, name: str, choice: str) -> Save:
    """Use one of them.

    Raises:
        ValueError: it cannot be used, or not on this. The message says why.
    """
    ways: dict[str, Callable[[], Save]] = {
        "swaps": lambda: crown.swap(save, rules, int(choice)),
        "retheme": lambda: crown.retheme(save, rules),
        "strikes": lambda: crown.strike(save, rules, choice),
        "bans": lambda: crown.ban(save, rules, choice),
        "first_boon": lambda: crown.first_boon(save, rules, choice),
        "all_in": lambda: crown.all_in(save, rules, int(choice)),
    }
    if name not in ways:
        raise ValueError(f"There is no upgrade {name}.")
    try:
        return ways[name]()
    except NothingToOfferError as error:  # no other theme can be played
        raise ValueError(f"No other theme can be played. {error}") from error
