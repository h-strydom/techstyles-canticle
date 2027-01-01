"""Writes what a result file showed, and the proofs that follow from it. Nothing else writes a proof."""

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TypedDict, cast

from crucible.bench import castle, castle_judge, fresh, result
from crucible.bench.fresh import StaleError
from crucible.bench.judge import PROVEN, WRONG, Verdict, judge, uncaught
from crucible.bench.plan import Plan, Stored, as_stored, from_stored
from crucible.civs.load import DATA, Catalogue
from crucible.civs.offer import digest
from crucible.give.commands import UndeliverableError
from crucible.give.sent import sent
from crucible.give.take import effects_of

RECORDS = "projects/crucible/proofs"


class _Record(TypedDict):
    game: str
    plan: dict[str, object]
    values: list[tuple[int, int, float]]


@dataclass(frozen=True)
class Places:
    """Where a reading is written: the records into the repository, the proofs into the data."""

    repository: Path
    data: Path = DATA


class TrapError(Exception):
    """A trap of the match did not come out wrong."""


type AnyPlan = Plan | castle.CastlePlan


def match_name(plan: AnyPlan, verdict: Verdict) -> str:
    """Give what a result file calls the match of one version. Only a proven one is written this way."""
    return f"bench-{plan.mark} {verdict.subject.key} {verdict.subject.version}"


def _write_proofs(plan: AnyPlan, verdicts: list[Verdict], game: str, date: str, data: Path) -> None:
    folder = data / "proofs"
    # A version may stand in several seats. It is proven only when every one of them shows it.
    real = [v for v in verdicts if not v.subject.trap]
    wrong = {(v.subject.key, v.subject.version) for v in real if v.what == WRONG}
    short = {(v.subject.key, v.subject.version) for v in real if v.what != PROVEN} - wrong
    for verdict in real:
        subject = verdict.subject
        named = (subject.key, subject.version)
        if verdict.what not in (PROVEN, WRONG) or named in short or (verdict.what == PROVEN and named in wrong):
            continue
        path = folder / f"{subject.key.split('/')[0]}.json"
        found = (
            cast("dict[str, dict[str, object]]", json.loads(path.read_text(encoding="utf-8"))) if path.exists() else {}
        )
        versions = found.setdefault(subject.key, {})
        if verdict.what == WRONG:
            _ = versions.pop(subject.version, None)
        else:
            versions[subject.version] = {
                "results": f"{RECORDS}/bench-{plan.mark}.json",
                "match": match_name(plan, verdict),
                "effects": subject.effects,
                "delivered": subject.delivered,
                "targets": subject.targets,
                "game": game,
                "date": date,
            }
        folder.mkdir(parents=True, exist_ok=True)
        text = json.dumps({key: each for key, each in found.items() if each}, indent=1, sort_keys=True)
        _ = path.write_text(text + "\n", encoding="utf-8")


type _Borne = set[tuple[str, str, str, str]]  # match, delivery, targets and game


def _judged(catalogue: Catalogue, plan: AnyPlan, values: result.Values) -> tuple[list[Verdict], str]:
    """Give the verdicts, and why nothing of the match can be believed, if so."""
    if isinstance(plan, castle.CastlePlan):
        blind = castle_judge.blind(plan, values)
        return castle_judge.judge(
            plan, values
        ), f"A player with nothing could train: {', '.join(blind)}" if blind else ""
    verdicts = judge(catalogue, plan, values)
    said = "; ".join(
        f"{v.subject.key} {v.subject.version} ({'not given' if v.subject.withheld else 'shifted'}): {v.what}"
        for v in uncaught(verdicts)
    )
    return verdicts, f"A trap did not come out wrong: {said}" if said else ""


def _as_given(catalogue: Catalogue, verdict: Verdict) -> bool:
    """Say whether this one was given as a battle gives it now. A castle match tries more than one way."""
    try:
        now = sent(catalogue, effects_of(catalogue.piece(verdict.subject.key), verdict.subject.version))
    except (UndeliverableError, KeyError):
        return False
    return now.delivered == verdict.subject.delivered


def _borne(catalogue: Catalogue, path: Path) -> _Borne:
    """Give what a record bears out."""
    kept = cast("_Record", json.loads(path.read_text(encoding="utf-8")))
    plan: AnyPlan = (
        castle.from_stored(cast("castle.Stored", cast("object", kept["plan"])))
        if kept["plan"].get("kind") == castle.KIND
        else from_stored(cast("Stored", cast("object", kept["plan"])))
    )
    values = {(line, stage): value for line, stage, value in kept["values"]}
    verdicts, unbelieved = _judged(catalogue, plan, values)
    if unbelieved:
        return set()
    return {
        (match_name(plan, v), v.subject.delivered, v.subject.targets, kept["game"])
        for v in verdicts
        if v.what == PROVEN
    }


def unbacked(catalogue: Catalogue, repository: Path) -> list[str]:
    """Name the proofs that no record of the bench bears out, such as one that somebody wrote by hand."""
    found: list[str] = []
    records: dict[Path, _Borne] = {}
    for piece in catalogue.pieces.values():
        for version, proof in piece.proofs.items():
            if not proof.results.startswith(f"{RECORDS}/"):
                found.append(f"{piece.key} {version}")
                continue
            path = repository / proof.results
            if not path.is_file() or proof.effects != digest(effects_of(piece, version)):
                continue  # `offer` refuses these already.
            if path not in records:
                records[path] = _borne(catalogue, path)
            if (proof.match, proof.delivered, proof.targets, proof.game) not in records[path]:
                found.append(f"{piece.key} {version}")
    return found


def record(catalogue: Catalogue, plan: AnyPlan, file: Path, game: str, places: Places) -> list[Verdict]:
    """Judge a result file, keep what it said in the repository and write the proofs.

    Raises:
        StaleError: the game of the match is not the current one.
        result.UnreadableError: the file is not the result of this match.
        TrapError: a trap did not come out wrong, so that nothing of the match can be believed.
    """
    fresh.check(catalogue)
    if game != catalogue.game:
        raise StaleError(
            f"The match was played with {game}, and the data is for {catalogue.game}. "
            + "For a newer game, raise the version in civs/data/game.json by hand and play again."
        )
    content = file.read_bytes()
    values = result.read(content, plan.mark)
    verdicts, unbelieved = _judged(catalogue, plan, values)
    if unbelieved:
        raise TrapError(f"This match proves nothing. {unbelieved}")
    date = datetime.fromtimestamp(file.stat().st_mtime, UTC).date().isoformat()
    kept = {
        # First, so that looking a match up does not read through all the numbers.
        "proven": [match_name(plan, v) for v in verdicts if v.what == PROVEN],
        "game": game,
        "date": date,
        "file": hashlib.sha256(content).hexdigest(),
        "plan": castle.as_stored(plan) if isinstance(plan, castle.CastlePlan) else as_stored(plan),
        "values": [[line, stage, value] for (line, stage), value in sorted(values.items())],
        "others": [
            {"piece": v.subject.key, "version": v.subject.version, "what": v.what, "why": v.why}
            for v in verdicts
            if v.what != PROVEN
        ],
    }
    path = places.repository / RECORDS / f"bench-{plan.mark}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(json.dumps(kept, separators=(",", ":")) + "\n", encoding="utf-8")
    _write_proofs(plan, [v for v in verdicts if _as_given(catalogue, v)], game, date, places.data)
    return verdicts
