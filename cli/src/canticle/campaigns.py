"""The campaigns of `ror-missions`, as a part. All work is done by its own command."""

import os
import subprocess
import sys
from pathlib import Path

from canticle.options import Options
from canticle.parts import Part, State, Thing
from ror_missions.documents import campaign_slug
from ror_missions.installed import installed_version, names_of
from ror_missions.kept import KEPT, all_missions
from ror_missions.live import live_campaigns, subscribed
from ror_missions.screens import screen_of
from userfolder.marker import campaign_of


def things() -> list[Thing]:
    """Return every campaign, the finished ones first."""
    published = {live.title for live in live_campaigns()}
    titles = dict.fromkeys(mission.campaign for mission in all_missions(KEPT))
    found = [_thing(title, title in published) for title in titles]
    return sorted(found, key=lambda thing: not thing.finished)


def _thing(title: str, published: bool) -> Thing:
    screen = screen_of(campaign_slug(title))
    return Thing(title, screen.get("finished", False), published, screen.get("testing", False))


def _state(mods: Path, thing: Thing, number: int | None) -> State:
    online = number is not None and subscribed(mods, number)
    folders = (mods / "local" / name for name in names_of(thing.title))
    folder = next((each for each in folders if os.path.lexists(each)), None)
    if folder is None:
        return State(thing, subscribed=online)
    ours = campaign_of(folder) == campaign_slug(thing.title)
    return State(thing, here=True, ours=ours, version=installed_version(folder), subscribed=online)


def states(mods: Path) -> list[State]:
    numbers = {live.title: live.number for live in live_campaigns()}
    return [_state(mods, thing, numbers.get(thing.title)) for thing in things()]


def _waited(words: list[str]) -> int:
    """Run a process to its end, also through Ctrl+C: it gets that too, and has to tidy up before it goes."""
    stopped = False
    with subprocess.Popen(words) as child:
        while True:
            try:
                done = child.wait()
                break
            except KeyboardInterrupt:
                stopped = True
    if stopped:
        raise KeyboardInterrupt
    return done


def _ror_missions(words: list[str]) -> int:
    # A process of its own, so that this one holds no compiled library that a take from the menu has to replace.
    _ = sys.stdout.flush()
    return _waited([sys.executable, "-m", "ror_missions", "install", *words])


def _only(titles: tuple[str, ...]) -> list[str]:
    return [word for title in titles for word in ("--only", title)]


def install(titles: tuple[str, ...], everything: bool, options: Options) -> int:
    done = _ror_missions(options.words(game=True)) if everything else 0
    if titles and not done:
        done = _ror_missions([*_only(titles), *options.words(game=True)])
    return done


def remove(titles: tuple[str, ...], everything: bool, options: Options) -> int:
    return _ror_missions(["--remove", *([] if everything else _only(titles)), *options.words()])


CAMPAIGNS = Part(things, states, install, remove)
