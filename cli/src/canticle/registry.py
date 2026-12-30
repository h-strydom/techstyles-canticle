"""Every part that the command installs and removes."""

from collections.abc import Sequence

from canticle.campaigns import CAMPAIGNS
from canticle.options import Options
from canticle.parts import Part

PARTS: tuple[Part, ...] = (CAMPAIGNS,)


def _each(parts: Sequence[Part], titles: Sequence[str], everything: bool, options: Options, *, install: bool) -> int:
    done = 0
    for part in parts:
        mine = tuple(thing.title for thing in part.things() if thing.title in titles)
        if mine or everything:
            done = max(done, (part.install if install else part.remove)(mine, everything, options))
    return done


def install(titles: Sequence[str], options: Options, *, everything: bool = False) -> int:
    return _each(PARTS, titles, everything, options, install=True)


def remove(titles: Sequence[str], options: Options, *, everything: bool = False) -> int:
    return _each(PARTS, titles, everything, options, install=False)
