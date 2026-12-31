"""The short status on top."""

from pathlib import Path

from canticle.checkout import summary
from canticle.options import Options
from canticle.parts import State
from canticle.registry import PARTS
from ror_missions.swap import KEPT_ASIDE, kept_copies
from userfolder.profile import NoProfileError, find_profile, games_folder
from userfolder.running import game_runs

RUNS = {True: "running. Close it before you change anything.", False: "not running", None: "Windows did not say."}


def _installed(state: State) -> str:
    if not state.ours:
        return "a folder of this name that Canticle did not install"
    return f"installed here at version {state.version}" if state.version else "installed here"


def described(state: State) -> str:
    if not state.thing.published:
        return _installed(state) if state.here else "not installed"
    if state.here:
        rest = " and subscribed: the game lists it twice" if state.subscribed else "; on the mod site, not subscribed"
        return _installed(state) + rest
    return "subscribed on the mod site" if state.subscribed else "not installed; on the mod site, not subscribed"


def table(states: list[State]) -> list[str]:
    """One line for each, and one for all the unfinished that are nowhere."""
    nowhere = [
        each for each in states if not (each.thing.finished or each.thing.testing or each.here or each.subscribed)
    ]
    shown = [each for each in states if each not in nowhere]
    titles = {each: each.thing.name + each.thing.note for each in shown}
    width = max(map(len, titles.values()), default=0)
    lines = [f"  {titles[each]:<{width}}  {described(each)}" for each in shown]
    if nowhere:
        lines.append(f"  Unfinished, not installed: {', '.join(each.thing.name for each in nowhere)}")
    return lines


def old_copies(mods: Path) -> list[str]:
    """Say how much is kept aside of mods that were replaced, when anything is."""
    found = kept_copies(mods)
    if not found:
        return []
    size = sum(file.stat().st_size for folder in found for file in folder.rglob("*") if file.is_file())
    what = "copy of a mod is" if len(found) == 1 else "copies of mods are"
    return ["", f"{len(found)} old {what} kept in {mods / KEPT_ASIDE}, {size / 1_000_000:.1f} MB."]


def status(options: Options) -> list[str]:
    lines = [summary(), f"The game: {RUNS[game_runs()]}"]
    try:
        profile, choice = find_profile(games_folder(), options.profile)
    except NoProfileError as problem:
        return [*lines, str(problem)]
    lines += [choice] if choice else []
    states = [state for part in PARTS for state in part.states(profile / "mods")]
    return [*lines, "", *table(states), *old_copies(profile / "mods")]
