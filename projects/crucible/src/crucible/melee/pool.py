"""What can be rolled. A player is only offered what a match has shown (rules 6 and 9 of the plan).

A pool marked as test data is for tests and for looking at the rules. It is never offered.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from crucible.civs.load import BadDataError, effect
from crucible.civs.load import load as civs
from crucible.civs.model import Effect, Proof
from crucible.civs.offer import fault
from crucible.give.able import why_not
from crucible.goals import GOALS
from crucible.king import KingBonus
from crucible.melee.model import Kind

FILE = Path(__file__).parent / "data" / "pool.json"
_TAKES = ("forbid", "forbid_research", "no_woods")


@dataclass(frozen=True)
class Modifier:
    """A Global, Boon or Curse. Each level does its effects once more and costs its points once more."""

    id: str
    name: str
    kind: Kind
    points: int
    levels: int = 1  # 0: no last level, so that enemies can grow without a limit
    effects: tuple[Effect, ...] = ()
    proof: Proof | None = None
    plan: str = ""  # of a rule that takes a possibility, for the Crucible only: the other plan that it asks for
    weakens: tuple[str, ...] = ()  # of a Curse: the kinds of answer to a theme that it blunts
    wild: bool = False  # of a Boon: it turns a run round, is only in its picks, and seldom
    gives: str = ""  # of a wild Boon, whose name is only its title: what you get
    costs: str = ""  # and what it takes from you
    needs: tuple[str, ...] = ()  # offered only to who can train one of these, "@name" being a list
    steps: tuple[float, ...] = ()  # of a Global: what its effects are worth at each level, in place of doing them again
    says: tuple[str, ...] = ()  # and the words of each
    asked: bool = False  # the owner wants it before a match showed it, as with the upgrades of the stores
    spoils: tuple[str, ...] = ()  # Boons that it takes the sense from, for an achievement; all are offered together


@dataclass(frozen=True)
class Opponent:
    """A civilization that the computer plays, and the modifiers that it was seen playing with."""

    civ: str
    proof: Proof | None = None
    seen: Mapping[str, Proof | None] = field(default_factory=dict[str, "Proof | None"])


@dataclass(frozen=True)
class Aim:
    """A goal other than Conquer, and the match that showed it working."""

    id: str
    proof: Proof | None = None


@dataclass(frozen=True)
class Pool:
    """Everything that a roll takes from."""

    opponents: tuple[Opponent, ...] = ()
    modifiers: tuple[Modifier, ...] = ()
    test: bool = False
    goals: tuple[Aim, ...] = ()  # besides Conquer, which every battle can have
    king_bonus: KingBonus | None = None  # for who kills a King, in a free for all for the King
    king_proof: Proof | None = None


class _Modifier(TypedDict):
    id: str
    name: str
    kind: str
    points: int
    levels: NotRequired[int]
    effects: NotRequired[list[dict[str, object]]]
    proof: NotRequired[dict[str, str]]
    plan: NotRequired[str]
    weakens: NotRequired[list[str]]
    rarity: NotRequired[str]  # of a Boon: "common" or "wild"
    gives: NotRequired[str]
    costs: NotRequired[str]
    needs: NotRequired[list[str]]
    spoils: NotRequired[list[str]]
    steps: NotRequired[list[float]]
    says: NotRequired[list[str]]
    asked: NotRequired[bool]


class _Opponent(TypedDict):
    civ: str
    proof: NotRequired[dict[str, str]]
    seen: dict[str, dict[str, str]]


class _Aim(TypedDict):
    id: str
    proof: NotRequired[dict[str, str]]


class _KingBonus(TypedDict):
    stock: bool
    trickle: int
    room: int
    line: bool
    draws: int
    proof: NotRequired[dict[str, str]]


class _Pool(TypedDict):
    test: bool
    goals: NotRequired[list[_Aim]]
    enemies: list[_Opponent]
    modifiers: list[_Modifier]
    king_bonus: NotRequired[_KingBonus]


def _proof(raw: Mapping[str, str]) -> Proof | None:
    if not raw:
        return None
    level = int(raw.get("level", 1))
    return Proof(raw.get("results", ""), raw.get("match", ""), raw.get("effects", ""), level)


def _stepped(found: Modifier) -> None:
    if found.kind is not Kind.CURSE and found.levels != 1 and not found.steps:
        raise BadDataError(f"{found.id}: only a Curse has levels.")
    if (found.steps and found.kind is not Kind.GLOBAL) or len(found.steps) != len(found.says):
        raise BadDataError(f"{found.id}: only a Global has steps, and words for each.")


def _modifier(raw: _Modifier) -> Modifier:
    found = Modifier(
        id=raw["id"],
        name=raw["name"],
        kind=Kind(raw["kind"]),
        points=raw["points"],
        levels=len(raw.get("steps", [])) or raw.get("levels", 1),
        effects=tuple(effect(each) for each in raw.get("effects", [])),
        proof=_proof(raw.get("proof", {})),
        plan=raw.get("plan", ""),
        weakens=tuple(raw.get("weakens", [])),
        wild=raw.get("rarity", "common") == "wild",
        gives=raw.get("gives", ""),
        costs=raw.get("costs", ""),
        needs=tuple(raw.get("needs", [])),
        spoils=tuple(raw.get("spoils", [])),
        steps=tuple(raw.get("steps", [])),
        says=tuple(raw.get("says", [])),
        asked=raw.get("asked", False),
    )
    if raw.get("rarity", "common") not in ("common", "wild") or (found.wild and found.kind is not Kind.BOON):
        raise BadDataError(f"{found.id}: a Boon is common or wild, and nothing else has a rarity.")
    if found.wild and not (found.gives and found.costs):
        raise BadDataError(f"{found.id}: a wild Boon says what you get and what it takes.")
    # What a wild one takes is its price.
    takes = not found.wild and found.kind is not Kind.CURSE and any(each.do in _TAKES for each in found.effects)
    if (takes and not found.plan) or (found.plan and (found.kind is not Kind.GLOBAL or not takes)):
        raise BadDataError(f"{found.id}: what takes a possibility is a Global, and names the plan that it asks for.")
    if found.kind is not Kind.GLOBAL and found.points <= 0:
        raise BadDataError(f"{found.id}: a Boon helps and a Curse hurts, so its points are above 0.")
    _stepped(found)
    return found


def load(path: Path = FILE) -> Pool:
    """Read a pool file, with what has no proof too.

    Raises:
        BadDataError: an entry has no meaning.
    """
    raw = cast("_Pool", json.loads(path.read_text(encoding="utf-8")))
    modifiers = tuple(_modifier(each) for each in raw["modifiers"])
    if len({each.id for each in modifiers}) != len(modifiers):
        raise BadDataError("A modifier stands twice.")
    opponents = tuple(
        Opponent(
            civ=each["civ"],
            proof=_proof(each.get("proof", {})),
            seen={key: _proof(value) for key, value in each["seen"].items()},
        )
        for each in raw["enemies"]
    )
    goals = tuple(Aim(each["id"], _proof(each.get("proof", {}))) for each in raw.get("goals", []))
    if unknown := [each.id for each in goals if each.id not in GOALS]:
        raise BadDataError(f"There is no goal {unknown[0]}.")
    bonus, proof = None, None
    if found := raw.get("king_bonus"):
        bonus = KingBonus(found["stock"], found["trickle"], found["room"], found["line"], found["draws"])
        proof = _proof(found.get("proof", {}))
    return Pool(opponents, modifiers, raw["test"], goals, bonus, proof)


def _up_to_seen(modifier: Modifier, proof: Proof) -> Modifier:
    levels = min(modifier.levels, proof.level) if modifier.levels else proof.level
    return replace(modifier, levels=levels)


def offered(pool: Pool, repository: Path) -> Pool:
    """Keep what a written result shows. `repository` is where the result files are."""
    if pool.test:
        return Pool()
    catalogue = civs()
    modifiers = tuple(
        _up_to_seen(each, each.proof) if each.proof else each
        for each in pool.modifiers
        if not why_not(catalogue, each.effects) and (each.asked or not fault(each.proof, each.effects, repository))
    )
    asked: dict[str, Proof | None] = {each.id: None for each in modifiers if each.asked}
    goals = tuple(each for each in pool.goals if not fault(each.proof, None, repository))
    # What an enemy was seen with: a modifier with the same effects as today, or a goal.
    known = {each.id: each.effects for each in modifiers} | {each.id: None for each in goals}
    opponents = tuple(
        replace(
            each,
            seen={
                key: proof
                for key, proof in each.seen.items()
                if key in known and not fault(proof, known[key], repository)
            }
            | asked,
        )
        for each in pool.opponents
        if not fault(each.proof, None, repository)
    )
    bonus = None if fault(pool.king_proof, None, repository) else pool.king_bonus
    return Pool(opponents, modifiers, goals=goals, king_bonus=bonus, king_proof=pool.king_proof)
