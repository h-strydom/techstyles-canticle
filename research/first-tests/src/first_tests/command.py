"""The command `first-tests`: prints the numbers of an experiment, and what its plan says about them."""

import argparse
import json
import sys
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from first_tests import orders, palisade, stepping, steps
from first_tests.evidence import EvidenceError, Played, Verdict, load, spoiled
from matches.command import SETTINGS
from matches.desktop import SettingsError, read_settings
from matches.state import StateError


@dataclass(frozen=True)
class _Reader:
    why_left_out: Callable[[Played], str | None]
    describe: Callable[[Played], dict[str, object]]
    judge: Callable[[Sequence[Played]], Verdict]


def _judge_alone(matches: Sequence[Played]) -> Verdict:
    return stepping.judge(matches, needs_good_steps=False)


READERS = {
    "orders": _Reader(orders.why_left_out, orders.describe, orders.judge),
    "palisade": _Reader(palisade.why_left_out, palisade.describe, palisade.judge),
    "stepping": _Reader(stepping.why_left_out, stepping.describe, stepping.judge),
    "stepping-alone": _Reader(stepping.why_left_out, stepping.describe, _judge_alone),
    "steps": _Reader(steps.why_left_out, steps.describe, steps.judge),
}


class _Options(argparse.Namespace):
    what: str = ""
    folder: Path = Path()
    batches: list[str] = []  # noqa: RUF012 argparse replaces it, nothing changes it
    store: Path | None = None
    earlier: Path | None = None
    outside: list[Path] = []  # noqa: RUF012 as above


def _alone(matches: Sequence[Played], earlier: Sequence[Played]) -> dict[str, object]:
    more: dict[str, object] = {"without deciding": asdict(stepping.judge(matches, 8, needs_good_steps=False))}
    if earlier:
        more["against the earlier matches"] = {
            f"speed {speed}": asdict(stepping.compare(earlier, matches, speed)) for speed in (2, 8)
        }
    return more


def _more(what: str, matches: Sequence[Played], earlier: Sequence[Played]) -> dict[str, object]:
    if what == "stepping-alone":
        return _alone(matches, earlier)
    if what == "steps":
        numbers: dict[str, object] = {f"also at speed {speed}": steps.also(matches, speed) for speed in (2, 8)}
        return numbers | {"without deciding": asdict(steps.judge(matches, 8))}
    if what == "orders":
        return {
            "without deciding": [asdict(orders.judge(matches, speed)) for speed in (4, 8)],
            "speed for tests": orders.speed_for_tests(matches),
        }
    if what == "palisade":
        return {"the gap": palisade.judge_gap(matches)}
    trials = any(fight.setting for match in matches for fight in stepping.fights_of(match))
    more: dict[str, object] = {"settings of the trials": stepping.settings(matches)} if trials else {}
    return more | {"without deciding": asdict(stepping.judge(matches, 8))}


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command.

    Returns:
        0 when the numbers could be read, whatever they say, and 2 when not.
    """
    parser = argparse.ArgumentParser(
        prog="first-tests", description="Reads the records of EXP-20261225-05 to 07, 13 and 14."
    )
    _ = parser.add_argument("what", choices=list(READERS))
    _ = parser.add_argument("folder", type=Path, help="the folder of the experiment")
    _ = parser.add_argument("batches", nargs="+", help="the batches that count, such as speed-2.json")
    _ = parser.add_argument("--store", type=Path, help="where the raw files are, when the local settings do not say it")
    _ = parser.add_argument("--outside", type=Path, action="append", default=[], help="what `uv run orders` printed")
    _ = parser.add_argument("--earlier", type=Path, help="for stepping-alone: the experiment to compare with")
    options = parser.parse_args(arguments, _Options())
    reader = READERS[options.what]
    try:
        store = options.store or Path(read_settings(SETTINGS.expanduser())["store"])
        matches = load(options.folder, store / options.folder.resolve().name, options.batches, options.outside)
        earlier = (
            load(options.earlier, store / options.earlier.resolve().name, options.batches) if options.earlier else []
        )
        numbers: dict[str, object] = {}
        for match in matches:
            numbers[match.name] = {"left out": reader.why_left_out(match)} | reader.describe(match)
        if undecided := spoiled(options.folder):
            numbers["verdict"] = asdict(undecided)
        else:
            numbers |= {"verdict": asdict(reader.judge(matches))} | _more(options.what, matches, earlier)
    except (EvidenceError, SettingsError, StateError) as problem:
        print(f"Stopped: {problem}", file=sys.stderr)
        return 2
    print(json.dumps(numbers, indent=2, ensure_ascii=False))
    return 0
