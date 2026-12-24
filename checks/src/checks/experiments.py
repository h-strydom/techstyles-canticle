"""RES-1 to RES-3, RUN-1 to RUN-4 and FND-5: a plan before the matches, and records that stay."""

import re
from collections import Counter
from collections.abc import Iterator
from datetime import date, timedelta
from functools import partial

from checks.context import Context, Edit
from checks.findings import read_findings
from checks.matches import read_matches
from checks.problem import Problem
from checks.records import Field, has_part, is_open, part, split_list, values, without, wrong_lines
from checks.settings import EXPERIMENTS as FOLDER
from checks.settings import MATCHES

NAME = re.compile(rf"(?P<folder>{FOLDER}(?P<id>EXP-\d{{8}}-\d\d)-[a-z0-9-]+/)(?P<file>.+)")
FINDING = r".*\]\(\.\./\.\./findings/F-\d{4}-\S+\).*"
# "Not yet" is the form. The others are what somebody writes in its place.
NOT_REVIEWED = re.compile(r"(not|no|none|nobody|never|pending|todo|n/a|-|\?)(\W.*)?", re.IGNORECASE)
SLACK = timedelta(days=1)
PLAN = (
    Field("Searched", "RES-2", r".+", "the words that you looked for in the findings"),
    Field("Found", "RES-2", rf"nothing\b.*|{FINDING}", "nothing, or links to findings and why they do not answer it"),
    Field("Main measure", "RUN-3", r".+", "the one measure that decides"),
    Field("Pass", "RUN-3", r".+", "the exact rule"),
    Field("Fail", "RUN-3", r".+", "the exact rule"),
    Field("Undecided", "RUN-3", r".+", "the exact rule"),
    Field("Stop", "RUN-3", r".*\d.*", "the number of games, or the sequential test and its largest number"),
    Field("Review", "RES-3", r".+", "who tried to break the plan and what changed, or `not yet`"),
)
RESULTS = (
    Field("Status", "RUN-1", r"proposed|accepted", "proposed or accepted"),
    Field("Outcome", "RUN-3", r"pass|fail|undecided|abandoned", "pass, fail, undecided or abandoned"),
    Field("Plan", "RUN-2", r"[0-9a-f]{40}", "the whole hash of the commit with the plan"),
)
FINDINGS = Field("Findings", "FND-5", FINDING, "a link to each finding, also when it did not work")


def _wrong_plan(text: str) -> Iterator[tuple[str, str]]:
    yield from wrong_lines(text, PLAN)
    if (
        not part(text, "Method")
        or not has_part(text, "Deviations")
        or "\n## " in text.partition("\n## Deviations\n")[2]
    ):
        yield "RUN-3", "Say under `## Method` how it is done, and have `## Deviations` as the last part."
    if is_open(text):
        yield "RUN-3", "A title or part of the plan still starts with ... Fill it in."


def _check_commit(context: Context, folder: str, commit: str, *, reviewed: bool) -> Iterator[tuple[str, str]]:
    """Check that a plan was committed and complete, and that it is still the same."""
    known = any(commit == one.hash for one in context.commits)
    plan = context.at(commit, f"{folder}plan.md") if known else ""
    if not plan:
        yield "RUN-2", f"The commit {commit[:10]} on this branch must hold the plan. Without a plan nothing counts."
        return
    for rule, wrong in _wrong_plan(plan):
        yield rule, f"In the commit {commit[:10]} the plan was not complete. {wrong}"
    if reviewed and NOT_REVIEWED.fullmatch(values(plan).get("Review", "")):
        yield "RES-3", f"In the commit {commit[:10]} nobody had reviewed the plan."
    now = _plan(context, folder)
    if split_list(plan, "Deviations")[0] != split_list(now, "Deviations")[0]:
        yield "RUN-3", "The plan changed after the start. Put it back, and describe the change under Deviations."


def _check_date(context: Context, path: str, commit: str) -> Iterator[Problem]:
    """Check that a plan is not newer than its matches. A day of slack covers time zones and a night."""
    name = MATCHES.fullmatch(path)
    planned = next((one.date for one in context.commits if one.hash == commit), "")
    try:
        played = date.fromisoformat(name["date"] if name else "")
    except ValueError:
        yield Problem(path, 0, "RUN-4", "The name of this file holds no real date. Name it matches-YYYYMMDD.jsonl.")
        return
    if planned and date.fromisoformat(planned) > played + SLACK:
        text = f"The plan in the commit {commit[:10]} is later than these matches. They do not count for it."
        yield Problem(path, 0, "RUN-2", text)


def _is_relied_on(context: Context, folder: str, findings: str) -> bool:
    """Say whether a finding that is no longer proposed links to these results, or they to it."""
    results = f"{folder.removeprefix('research/')}results.md"
    for path, text in read_findings(context.tree).items():
        if values(text).get("Status") != "proposed" and (results in text or path.rpartition("/")[2] in findings):
            return True
    return False


def _check_results(context: Context, folder: str, name: str, *, played: bool) -> Iterator[tuple[str, str]]:
    text = context.tree.text(f"{folder}results.md") or ""
    lines = values(text)
    abandoned = lines.get("Outcome") == "abandoned"
    if not text.startswith(f"# {name}: ") or not part(text, "Result"):
        yield "RUN-1", f"Start with `# {name}: ` and a title, and fill the part `## Result`."
    if is_open(text):
        yield "RUN-1", "A title or part of the results still starts with ... Fill it in."
    yield from wrong_lines(text, RESULTS)
    if not (abandoned and lines.get("Findings") == "none"):
        yield from wrong_lines(text, [FINDINGS])
    if lines.get("Status") == "proposed" and _is_relied_on(context, folder, lines.get("Findings", "")):
        yield "FND-5", "Its finding is no longer proposed, so write `- Status: accepted`."
    if re.fullmatch(r"[0-9a-f]{40}", lines.get("Plan", "")):
        yield from _check_commit(context, folder, lines["Plan"], reviewed=played or not abandoned)


def _wrong_edit(context: Context, edit: Edit) -> tuple[str, str] | None:
    name = NAME.fullmatch(edit.path)
    file = name["file"] if name else ""
    old, new = split_list(edit.old, "Deviations")[1], split_list(edit.new, "Deviations")[1]
    if file == "plan.md" and not edit.new:
        # Matches and results cannot be removed, so only a plan without them can move.
        if context.was_moved(edit, FOLDER):
            return None
        return "RUN-1", "An experiment stays, also a failed one. Write results.md with the outcome abandoned."
    if file == "plan.md" and not old <= new:
        return "RUN-3", "A line under Deviations is never changed or removed."
    if file == "results.md":
        reopened = values(edit.new).get("Status") != "accepted"
        changed = without(edit.old, "Status") != without(edit.new, "Status")
        if not edit.new or (values(edit.old).get("Status") == "accepted" and (changed or reopened)):
            return "RUN-1", "Results are never removed, and accepted ones never changed. Write a new experiment."
    if MATCHES.fullmatch(edit.path) and not Counter(edit.old.splitlines()) <= Counter(edit.new.splitlines()):
        return "RUN-4", "A stored match is never changed or removed. Only add lines."
    return None


def _check_number(context: Context, folder: str, folders: dict[str, str]) -> str | None:
    """Return what to do when another experiment has the same number."""
    twins = [other for other, number in folders.items() if number == folders[folder] and other != folder]
    if not twins:
        return None
    pair, files = [folder, *twins], context.tree.files
    if not all(any(MATCHES.fullmatch(file) and file.startswith(one) for file in files) for one in pair):
        return (
            f"The number {folders[folder]} is used twice. Move the plan that has no matches to the next free number:"
            " change its folder and its first line, and nothing else in that commit."
        )
    noted = {line for one in pair for line in split_list(_plan(context, one), "Deviations")[1]}
    if any(f"- Same number as {one.split('/')[-2]}" in noted for one in pair):
        return None
    other = twins[0].split("/")[-2]
    return f"Two played experiments have this number. Both stay. Add under Deviations here: `- Same number as {other}`"


def _plan(context: Context, folder: str) -> str:
    path = f"{folder}plan.md"
    return (context.tree.text(path) or "") if context.tree.has(path) else ""


def _check_experiment(context: Context, folder: str, name: str) -> Iterator[Problem]:
    plan = f"{folder}plan.md"
    text = _plan(context, folder)
    if not text.startswith(f"# {name}: "):
        yield Problem(plan, 1, "RUN-1", f"The plan must exist, and start with `# {name}: ` and the question.")
        return
    for rule, wrong in _wrong_plan(text):
        yield Problem(plan, 1, rule, wrong)
    if context.tree.has(f"{folder}results.md"):
        played = any(MATCHES.fullmatch(path) and path.startswith(folder) for path in context.tree.files)
        for rule, wrong in _check_results(context, folder, name, played=played):
            yield Problem(f"{folder}results.md", 1, rule, wrong)


def _check_matches(context: Context) -> Iterator[Problem]:
    plans: dict[tuple[str, str], str] = {}
    for item in dict.fromkeys(read_matches(context)):
        if isinstance(item, Problem):
            yield item
            continue
        path, commit = item
        yield from _check_date(context, path, commit)
        _ = plans.setdefault((path.rpartition("/")[0] + "/", commit), path)
    for (folder, commit), path in plans.items():
        for rule, wrong in _check_commit(context, folder, commit, reviewed=True):
            yield Problem(path, 1, rule, wrong)


def check(context: Context) -> Iterator[Problem]:
    """Check each experiment, and what happened to the older records."""
    folders: dict[str, str] = {}
    for path in context.tree.files:
        name = NAME.fullmatch(path)
        if name:
            _ = folders.setdefault(name["folder"], name["id"])
        elif path.startswith(FOLDER) and path != f"{FOLDER}README.md":
            yield Problem(path, 1, "RUN-1", f"Put this in a folder {FOLDER}EXP-YYYYMMDD-NN-slug/.")
    for folder, number in folders.items():
        double = _check_number(context, folder, folders)
        if double:
            yield Problem(f"{folder}plan.md", 1, "RUN-1", double)
        yield from _check_experiment(context, folder, number)
    yield from _check_matches(context)
    yield from context.wrong_edits(FOLDER, partial(_wrong_edit, context))
