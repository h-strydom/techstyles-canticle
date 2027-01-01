"""Writes a chosen battle as a scenario without the app, to look at it in the game.

`crucible-look FOLDER --seed 5 --map black-forest --enemy Franks --enemy Goths --goal king --curse 1:war_drums:2`
writes `FOLDER/canticle-crucible.aoe2scenario` and says what is in it. `crucible-look --read FILE --mark N` says what
the report of that battle holds.
"""

import argparse
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

from crucible import report, scenario_file
from crucible.battle import Battle, new_mark
from crucible.civs import load as civs
from crucible.goals import CONQUER, GOALS
from crucible.maps.archetypes import ALL
from crucible.melee import crown, glory
from crucible.melee import pool as pools
from crucible.melee.battle_of import CannotPlayError, battle_of
from crucible.melee.curses import chosen
from crucible.melee.model import Chosen, Enemy, Kind, Rolled, Side
from crucible.melee.pool import Modifier, Pool
from crucible.melee.prices import DIFFICULTIES
from crucible.melee.save import Save
from crucible.melee.yours import Yours, yours
from crucible.mixing.model import Mixing, Swap
from crucible.mixing.stock import unproven
from crucible.session import SCENARIO
from crucible.sites import lure
from crucible.sites.data import BY_ID, RESOURCES, SITES
from crucible.sites.place import NoSiteError


@dataclass
class Wanted:
    """What was asked for on the command line."""

    folder: Path | None = None
    name: str = SCENARIO
    seed: int = 1
    map: str = "arabia"
    dial: list[str] = field(default_factory=list[str])
    enemy: list[str] = field(default_factory=list[str])
    ally: str = ""
    apart: bool = False
    goal: str = CONQUER.id
    difficulty: str = "moderate"
    global_: list[str] = field(default_factory=list[str])
    boon: list[str] = field(default_factory=list[str])
    curse: list[str] = field(default_factory=list[str])
    upgrade: list[str] = field(default_factory=list[str])
    mastered: list[str] = field(default_factory=list[str])
    crown: list[str] = field(default_factory=list[str])
    civ: str = "Britons"
    swap: list[str] = field(default_factory=list[str])
    add: list[str] = field(default_factory=list[str])
    twice: str = ""
    lost: str = ""
    monument: str = ""
    ruin: list[str] = field(default_factory=list[str])
    lure: bool = False
    read: Path | None = None
    mark: int = 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="crucible-look", description=__doc__)
    _ = parser.add_argument("folder", nargs="?", type=Path, help="where the scenario is written")
    _ = parser.add_argument("--name", default=SCENARIO, help="of the file; the game names the report like it")
    _ = parser.add_argument("--seed", type=int, default=1, help="what the map follows from")
    _ = parser.add_argument("--map", default="arabia", choices=sorted(ALL))
    _ = parser.add_argument("--dial", action="append", default=[], metavar="NAME=VALUE")
    _ = parser.add_argument("--enemy", action="append", default=[], metavar="CIV", help="once for each enemy")
    _ = parser.add_argument("--ally", default="", metavar="CIV")
    _ = parser.add_argument("--apart", action="store_true", help="the enemies also fight each other")
    _ = parser.add_argument("--goal", default=CONQUER.id, choices=sorted(GOALS))
    _ = parser.add_argument("--difficulty", default="moderate", choices=DIFFICULTIES)
    _ = parser.add_argument("--global", dest="global_", action="append", default=[], metavar="ID")
    _ = parser.add_argument("--boon", action="append", default=[], metavar="ID")
    _ = parser.add_argument("--curse", action="append", default=[], metavar="ENEMY:ID[:LEVEL]")
    _ = parser.add_argument("--upgrade", action="append", default=[], metavar="ID:LEVEL", help="of the Glory Store")
    _ = parser.add_argument("--mastered", action="append", default=[], metavar="ID", help="of the Glory Store")
    _ = parser.add_argument("--crown", action="append", default=[], metavar="ID:LEVEL", help="of the Crown Shop")
    _ = parser.add_argument("--civ", default="Britons", help="the civilization that you play")
    _ = parser.add_argument("--swap", action="append", default=[], metavar="OWN=PIECE", help="as Your Civs")
    _ = parser.add_argument("--add", action="append", default=[], metavar="PIECE", help="beside your own ones")
    _ = parser.add_argument("--twice", default="", metavar="OWN", help="the own bonus that counts twice")
    _ = parser.add_argument("--lost", default="", metavar="TECH", help="the Lost Art")
    _ = parser.add_argument("--monument", choices=RESOURCES, help="put a monument on the map that gives this")
    ruins = [site.id for site in SITES if not site.monument]
    _ = parser.add_argument("--ruin", action="append", default=[], choices=ruins, help="once for each ruin")
    _ = parser.add_argument("--lure", action="store_true", help="send computer players to the sites")
    _ = parser.add_argument("--read", type=Path, metavar="FILE", help="say what a report file holds")
    _ = parser.add_argument("--mark", type=int, default=0, help="the number of the battle of --read")
    return parser


def _modifier(pool: Pool, name: str, kind: Kind) -> Modifier:
    for each in pool.modifiers:
        if each.id == name and each.kind is kind:
            return each
    known = ", ".join(each.id for each in pool.modifiers if each.kind is kind)
    raise ValueError(f"There is no {kind.value} {name}. There are: {known}.")


def _curses(pool: Pool, asked: Sequence[str], enemy: int) -> tuple[Chosen, ...]:
    found: list[Chosen] = []
    for each in asked:
        number, name, level = [*each.split(":"), "1"][:3]
        if int(number) == enemy:
            found.append(chosen(_modifier(pool, name, Kind.CURSE), int(level)))
    return tuple(found)


def _rolled(wanted: Wanted, pool: Pool) -> Rolled:
    """Put together the battle that was asked for, as if it had been rolled."""
    civs = wanted.enemy or ["Franks"]
    if any(not 0 < int(each.split(":")[0]) <= len(civs) for each in wanted.curse):
        raise ValueError(f"A curse names an enemy from 1 to {len(civs)}.")
    side = Side.ALLY if wanted.ally else Side.APART if wanted.apart else Side.ALONE
    return Rolled(
        number=0,
        seed=wanted.seed,
        difficulty=wanted.difficulty,
        potential=0,
        side=side,
        enemies=tuple(Enemy(civ, _curses(pool, wanted.curse, n)) for n, civ in enumerate(civs, start=1)),
        ally=wanted.ally,
        globals=tuple(chosen(_modifier(pool, each, Kind.GLOBAL)) for each in wanted.global_),
        boons=tuple(chosen(_modifier(pool, each, Kind.BOON)) for each in wanted.boon),
        goal=wanted.goal,
    )


def _levels(wanted: Wanted) -> dict[str, int]:
    """Read what was bought in the two stores."""
    levels: dict[str, int] = {}
    for asked, known in ((wanted.upgrade, glory.upgrades()), (wanted.crown, crown.upgrades())):
        found = dict(each.split(":", 1) for each in asked)
        if unknown := set(found) - set(known):
            raise ValueError(f"There is no upgrade {min(unknown)}. There are: {', '.join(known)}.")
        levels |= {name: int(level) for name, level in found.items()}
    return levels


def _mixing(wanted: Wanted) -> Mixing:
    """Put together the versions of the civilizations that were asked for. A swap is of the civilization it names."""
    mixing = Mixing(civ=wanted.civ, main=wanted.civ)
    swaps = tuple(Swap(*each.split("=", 1)) for each in wanted.swap)
    catalogue = civs.shipped()
    named = {catalogue.piece(each.base).civ for each in swaps} | {wanted.civ}
    for civ in sorted(named):
        mine = civ == wanted.civ
        mix = replace(
            mixing.of(civ),
            swaps=tuple(each for each in swaps if catalogue.piece(each.base).civ == civ),
            added=tuple(wanted.add) if mine else (),
            twice=wanted.twice if mine else "",
            lost=wanted.lost if mine else "",
        )
        mixing = replace(mixing, mixes=mixing.keeping(mix))
    return replace(mixing, unlocked=tuple(sorted(named - {wanted.civ})))


def _save(wanted: Wanted) -> Save:
    if unknown := set(wanted.mastered) - set(glory.upgrades()):
        raise ValueError(f"There is no upgrade {min(unknown)}.")
    return Save(upgrades=_levels(wanted), mastered=tuple(wanted.mastered), mixing=_mixing(wanted))


def _yours(save: Save) -> Yours:
    """Give what the player takes along, seen in the game or not: this is what a match is to show."""
    mine = yours(save.mixing, unproven(civs.shipped()))
    return crown.with_crowns(glory.with_upgrades(mine, save), save)


def battle(wanted: Wanted, pool: Pool) -> Battle:
    """Return the battle as the game gets it, on the map and with the dials that were asked for.

    Raises:
        ValueError: there is no such modifier or enemy.
        CannotPlayError: a modifier cannot be given.
    """
    save = _save(wanted)
    rolled = _rolled(wanted, pool)  # the ally is the one that was asked for, so nothing draws another
    ally = crown.ally_of(rolled, save, unproven(civs.shipped()))
    found = battle_of(rolled, pool, wanted.mark or new_mark(), _yours(save), ally)
    dials = dict(each.split("=", 1) for each in wanted.dial)
    return replace(found, kind=wanted.map, dials=tuple(sorted(dials.items())))


def _said(found: Battle) -> list[str]:
    lines = [f"Map: {found.kind}, seed {found.seed}, {dict(found.dials) or 'usual dials'}"]
    lines.append(f"Goal: {GOALS[found.goal].name}. Mark: {found.mark}")
    for number, each in enumerate(found.players, start=1):
        who = "you" if number == 1 else "computer"
        changes = f", {len(each.commands)} upgrade commands" if each.commands else ""
        lines.append(f"  {number} {each.civ} ({who}), team {each.team}, {len(each.effects)} effects{changes}")
    return lines


def _numbers(players: Sequence[report.Tally]) -> list[str]:
    """Give a line for each name, with one column for each player and "-" for what was not recorded."""
    names = dict.fromkeys(name for each in players for name in each.numbers)
    lines = [f"{'':34}" + "".join(f"{f'player {n}':>10}" for n in range(1, len(players) + 1))]
    lines += [f"{name:34}" + "".join(f"{each.numbers.get(name, '-'):>10}" for each in players) for name in names]
    for n, each in enumerate(players, start=1):
        for name, values in each.course.items():
            points = " ".join("-" if value is None else str(value) for value in values)
            lines.append(f"player {n}, {name} by the minute: {points}")
    return lines


def _sites(wanted: Wanted) -> list[int]:
    monument = [f"monument-{wanted.monument}"] if wanted.monument else []
    return [BY_ID[name] for name in (*monument, *wanted.ruin)]


def _read(file: Path, mark: int) -> int:
    found = report.read(file.read_bytes(), mark)
    print(f"{found.outcome.value}, second {found.second}, {found.difficulty}, enemies fallen: {found.defeated}")
    if found.players:
        print("\n".join(_numbers(found.players)))
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command."""
    wanted = Wanted()
    parser = _parser()
    _ = parser.parse_args(arguments, namespace=wanted)
    if wanted.read:
        return _read(wanted.read, wanted.mark)
    if wanted.folder is None:
        parser.error("say where the scenario is written")
    try:
        found = battle(wanted, pools.load())
        wanted.folder.mkdir(parents=True, exist_ok=True)
        path = wanted.folder / f"{wanted.name}.aoe2scenario"
        scenario_file.write(found, path, also=lure.add if wanted.lure else None, sites=_sites(wanted))
    except (ValueError, CannotPlayError, NoSiteError) as error:
        parser.error(str(error))
    said = [f"Site: {SITES[number].words}" for number in _sites(wanted)]
    for line in (
        *_said(found),
        *said,
        f"Set the difficulty in the game to {wanted.difficulty.title()}.",
        f"Written: {path}",
    ):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
