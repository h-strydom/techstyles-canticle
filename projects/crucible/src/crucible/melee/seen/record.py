"""Keeps what a match showed, and writes the proofs of the pool from it. Nothing else writes such a proof."""

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TypedDict, cast

from crucible.bench import fresh, result
from crucible.bench.fresh import StaleError
from crucible.bench.judge import PROVEN, WRONG
from crucible.civs.load import Catalogue
from crucible.melee.model import Kind
from crucible.melee.pool import Pool
from crucible.melee.seen.judge import Report, judge, uncaught
from crucible.melee.seen.plan import YOU, Plan, as_stored, from_stored

RECORDS = "projects/crucible/proofs"


class TrapError(Exception):
    """A trap of the match did not say no."""


class _Record(TypedDict):
    game: str
    plan: object
    values: list[tuple[int, int, float]]


@dataclass(frozen=True)
class Places:
    """Where a reading is written: the record into the repository, the proofs into the pool file.

    `game` is the version of the game that played the match, as whoever played it says.
    """

    repository: Path
    pool: Path
    game: str


@dataclass(frozen=True)
class Shown:
    """One thing that a match showed, under the name that its record gives it."""

    name: str
    part: str  # "enemy", "goal", "modifier" or "seen"
    key: str  # of the civilization, goal or modifier
    civ: str = ""  # of "seen": who played with it
    effects: str = ""
    level: int = 1


def shown(pool: Pool, plan: Plan, report: Report) -> list[Shown]:
    """Give all that one report proves. Nothing, when a trap of it passed."""
    if uncaught(report):
        return []
    match = f"melee-{plan.mark}"
    goals = [name for name, verdict in report.goals.items() if verdict.what == PROVEN]
    found = [Shown(f"{match} goal {name}", "goal", name) for name in goals]
    # A modifier is proven where all of its numbers were read.
    found += [
        Shown(f"{match} modifier {g.id} {g.level}", "modifier", g.id, "", g.effects, g.level)
        for g, verdict in report.numbers.items()
        if g.full and not g.withheld and verdict.what == PROVEN
    ]
    kinds = {each.id: each.kind for each in pool.modifiers}
    for player, verdict in report.play.items():
        if player == YOU or verdict.what != PROVEN:
            continue
        civ = plan.civs[player - 1]
        found.append(Shown(f"{match} enemy {civ}", "enemy", civ))
        found += [Shown(f"{match} seen {civ} {name}", "seen", name, civ) for name in goals]
        found += [
            Shown(f"{match} seen {civ} {g.id} {g.level}", "seen", g.id, civ, g.effects, g.level)
            for g, each in report.numbers.items()
            if g.player == player and not g.withheld and each.what == PROVEN and kinds[g.id] is not Kind.BOON
        ]
    return found


class _Entry(TypedDict, total=False):
    id: str
    civ: str
    proof: dict[str, object]
    seen: dict[str, dict[str, object]]


class _Pool(TypedDict):
    test: bool
    goals: list[_Entry]
    enemies: list[_Entry]
    modifiers: list[_Entry]


def _entry(entries: list[_Entry], field: str, value: str) -> _Entry:
    for each in entries:
        if each.get(field) == value:
            return each
    new = cast("_Entry", cast("object", {field: value}))
    entries.append(new)
    return new


def _proof(results: str, each: Shown) -> dict[str, object]:
    proof: dict[str, object] = {"results": results, "match": each.name}
    if each.effects:
        proof |= {"effects": each.effects, "level": each.level}
    return proof


def _write_pool(path: Path, results: str, found: list[Shown], wrong: set[str]) -> None:
    """Add what was shown. `wrong` names the modifiers and goals that lose their proof."""
    pool = cast("_Pool", json.loads(path.read_text(encoding="utf-8")))
    for entry in (*pool["modifiers"], *pool.get("goals", [])):
        if entry.get("id") in wrong:
            _ = entry.pop("proof", None)
    for each in sorted(found, key=lambda s: s.part != "enemy"):  # an enemy before what he was seen with
        proof = _proof(results, each)
        if each.part == "goal":
            _entry(pool.setdefault("goals", []), "id", each.key)["proof"] = proof
        elif each.part == "modifier":
            _entry(pool["modifiers"], "id", each.key)["proof"] = proof
        elif each.part == "enemy":
            entry = _entry(pool["enemies"], "civ", each.key)
            entry["proof"] = proof
            _ = entry.setdefault("seen", {})
        else:
            _entry(pool["enemies"], "civ", each.civ).setdefault("seen", {})[each.key] = proof
    _ = path.write_text(as_text(cast("Mapping[str, object]", cast("object", pool))), encoding="utf-8")


def as_text(pool: Mapping[str, object]) -> str:
    """Write a pool with one entry on a line, so that the file stays short however many matches filled it."""
    parts: list[str] = []
    for key, value in pool.items():
        if isinstance(value, list) and value:
            entries = ",\n".join(f"  {json.dumps(each, ensure_ascii=False)}" for each in cast("list[object]", value))
            parts.append(f" {json.dumps(key)}: [\n{entries}\n ]")
        else:
            parts.append(f" {json.dumps(key)}: {json.dumps(value)}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def record(catalogue: Catalogue, pool: Pool, plan: Plan, file: Path, places: Places) -> tuple[Report, list[Shown]]:
    """Judge a result file, keep what it said in the repository and write the proofs.

    Raises:
        StaleError: the game of the match is not the current one.
        result.UnreadableError: the file is not the result of this match.
        TrapError: a trap did not say no or the difficulty is another one, so that nothing can be believed.
    """
    fresh.check(catalogue)
    if (game := places.game) != catalogue.game:
        raise StaleError(f"The match was played with {game}, and the data is for {catalogue.game}.")
    content = file.read_bytes()
    values = result.read(content, plan.mark)
    report = judge(catalogue, pool, plan, values)
    missed = uncaught(report)
    found = shown(pool, plan, report)
    kept: dict[str, object] = {
        # First, so that looking a match up does not read through all the numbers.
        "proven": [each.name for each in found],
        "game": game,
        "date": datetime.fromtimestamp(file.stat().st_mtime, UTC).date().isoformat(),
        "file": hashlib.sha256(content).hexdigest(),
        "plan": as_stored(plan),
        "values": [[line, stage, value] for (line, stage), value in sorted(values.items())],
    }
    if missed:
        # The numbers stay, under a name that no proof points to, so that a changed rule can judge them again.
        said = "; ".join(missed)
        _keep(places.repository / RECORDS / f"melee-{plan.mark}-not-judged.json", kept | {"not_judged": said})
        raise TrapError(f"This match proves nothing: {said}. Its numbers are kept in {RECORDS}.")
    results = f"{RECORDS}/melee-{plan.mark}.json"
    _keep(places.repository / results, kept)
    refuted = {g.id for g, v in report.numbers.items() if g.full and not g.withheld and v.what == WRONG}
    refuted |= {name for name, verdict in report.goals.items() if verdict.what == WRONG}
    proven = {each.key for each in found if each.part in ("modifier", "goal")}
    _write_pool(places.pool, results, found, refuted - proven)
    return report, found


def _keep(path: Path, kept: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(json.dumps(kept, separators=(",", ":")) + "\n", encoding="utf-8")


def _borne(catalogue: Catalogue, pool: Pool, path: Path) -> set[tuple[str, str, int]]:
    """Give what a record bears out: match, effects and level."""
    kept = cast("_Record", json.loads(path.read_text(encoding="utf-8")))
    plan = from_stored(kept["plan"])
    values = {(line, stage): value for line, stage, value in kept["values"]}
    report = judge(catalogue, pool, plan, values)
    return {(each.name, each.effects, each.level) for each in shown(pool, plan, report)}


def unbacked(catalogue: Catalogue, pool: Pool, repository: Path) -> list[str]:
    """Name the proofs of the pool that no record bears out, such as one that somebody wrote by hand."""
    proofs = [(each.id, each.proof) for each in (*pool.goals, *pool.modifiers)]
    proofs += [(each.civ, each.proof) for each in pool.opponents]
    proofs += [(f"{each.civ} {key}", proof) for each in pool.opponents for key, proof in each.seen.items()]
    records: dict[str, set[tuple[str, str, int]]] = {}
    found: list[str] = []
    for name, proof in proofs:
        if proof is None:
            continue
        path = repository / proof.results
        if not proof.results.startswith(f"{RECORDS}/melee-") or not path.is_file():
            found.append(name)
            continue
        if proof.results not in records:
            records[proof.results] = _borne(catalogue, pool, path)
        if (proof.match, proof.effects, proof.level) not in records[proof.results]:
            found.append(name)
    return found
