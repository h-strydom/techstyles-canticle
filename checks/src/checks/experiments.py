"""RES-1 to RES-4, RUN-1 to RUN-4 and FND-5: a plan before the matches, and records that stay."""

import re
from collections.abc import Iterator

from checks.context import Context, Edit
from checks.matches import read_matches
from checks.problem import Problem
from checks.records import Field, has_part, part, split_list, values, without, wrong_lines
from checks.settings import MATCHES

FOLDER = "research/experiments/"
NAME = re.compile(rf"(?P<folder>{FOLDER}(?P<id>EXP-\d{{8}}-\d\d)-[a-z0-9-]+/)(?P<file>.+)")
FINDING = r".*\]\(\.\./\.\./findings/F-\d{4}-\S+\).*"
NOT_REVIEWED = "not yet"
PLAN = (
    Field("Searched", "RES-2", r".+", "the words that you looked for in the findings"),
    Field("Found", "RES-2", rf"nothing|{FINDING}", "links to findings, or nothing"),
    Field("Still open", "RES-2", r".+", "why that does not answer the question"),
    Field("Attempt", "RES-4", r"1|[2-5] of EXP-\d{8}-\d\d", "1, or 2 to 5 and the first try, such as 2 of EXP-NNNN"),
    Field("Main measure", "RUN-3", r".+", "the one measure that decides"),
    Field("Pass", "RUN-3", r".+", "the exact rule"),
    Field("Fail", "RUN-3", r".+", "the exact rule"),
    Field("Undecided", "RUN-3", r".+", "the exact rule"),
    Field("Stop", "RUN-3", r".*\d.*", "the number of games, or the sequential test and its largest number"),
    Field("Review", "RES-3", r".+", f"who tried to break the plan and what changed, or `{NOT_REVIEWED}`"),
)
RESULTS = (
    Field("Status", "RUN-1", r"proposed|accepted", "proposed or accepted"),
    Field("Outcome", "RUN-3", r"pass|fail|undecided|abandoned", "pass, fail, undecided or abandoned"),
    Field("Plan", "RUN-2", r"[0-9a-f]{40}", "the whole hash of the commit with the plan"),
)
FINDINGS = Field("Findings", "FND-5", FINDING, "a link to each finding, also when it did not work")


def _wrong_plan(text: str) -> Iterator[tuple[str, str]]:
    yield from wrong_lines(text, PLAN)
    if not part(text, "Method") or not has_part(text, "Deviations"):
        yield "RUN-3", "Say under `## Method` how it is done, and end with the part `## Deviations`."


def _check_commit(context: Context, folder: str, commit: str, *, reviewed: bool) -> Iterator[tuple[str, str]]:
    """Check that a plan was committed and complete, and that it is still the same."""
    known = any(commit == one.hash for one in context.commits)
    plan = context.at(commit, f"{folder}plan.md") if known else ""
    if not plan:
        yield "RUN-2", f"The commit {commit[:10]} on this branch must hold the plan. Without a plan nothing counts."
        return
    for rule, wrong in _wrong_plan(plan):
        yield rule, f"In the commit {commit[:10]} the plan was not complete. {wrong}"
    if reviewed and values(plan).get("Review") == NOT_REVIEWED:
        yield "RES-3", f"In the commit {commit[:10]} nobody had reviewed the plan."
    now = context.tree.text(f"{folder}plan.md") or ""
    if split_list(plan, "Deviations")[0] != split_list(now, "Deviations")[0]:
        yield "RUN-3", "The plan changed after the start. Put it back, and describe the change under Deviations."


def _check_attempts(plans: dict[str, tuple[str, str]]) -> Iterator[Problem]:
    """Check that each later try names the first one, and that no try is counted twice."""
    attempts = {name: values(text).get("Attempt", "") for name, (_, text) in plans.items()}
    for name, attempt in attempts.items():
        first = attempt.partition(" of ")[2]
        if first and (attempts.get(first) != "1" or list(attempts.values()).count(attempt) > 1):
            text = f"`Attempt: {attempt}` must name the first try of this idea, and a number that no other try has."
            yield Problem(f"{plans[name][0]}plan.md", 1, "RES-4", text)


def _check_results(context: Context, folder: str, name: str, *, played: bool) -> Iterator[tuple[str, str]]:
    text = context.tree.text(f"{folder}results.md") or ""
    lines = values(text)
    abandoned = lines.get("Outcome") == "abandoned"
    if not text.startswith(f"# {name}: ") or not part(text, "Result"):
        yield "RUN-1", f"Start with `# {name}: ` and a title, and fill the part `## Result`."
    yield from wrong_lines(text, RESULTS)
    if not (abandoned and lines.get("Findings") == "none"):
        yield from wrong_lines(text, [FINDINGS])
    if re.fullmatch(r"[0-9a-f]{40}", lines.get("Plan", "")):
        yield from _check_commit(context, folder, lines["Plan"], reviewed=played or not abandoned)


def _wrong_edit(edit: Edit, file: str) -> tuple[str, str] | None:
    old, new = split_list(edit.old, "Deviations")[1], split_list(edit.new, "Deviations")[1]
    if file == "plan.md" and not edit.new:
        return "RUN-1", "An experiment stays, also a failed one. Write results.md with the outcome abandoned."
    if file == "plan.md" and not old <= new:
        return "RUN-3", "A line under Deviations is never changed or removed."
    if file == "results.md" and values(edit.old).get("Status") == "accepted":
        same = without(edit.old, "Status") == without(edit.new, "Status")
        if not same or values(edit.new).get("Status") != "accepted":
            return "RUN-1", "Accepted results are never changed or removed. Write a new experiment or finding."
    if MATCHES.fullmatch(edit.path) and not set(edit.old.splitlines()) <= set(edit.new.splitlines()):
        return "RUN-4", "A stored match is never changed or removed. Only add lines."
    return None


def _plans(context: Context) -> Iterator[tuple[str, str, str] | Problem]:
    """Give id, folder and plan of each experiment, and a problem for what is in no such folder or has no plan."""
    folders: dict[str, str] = {}
    for path in context.tree.files:
        name = NAME.fullmatch(path)
        if name:
            _ = folders.setdefault(name["folder"], name["id"])
        elif path.startswith(FOLDER) and path != f"{FOLDER}README.md":
            yield Problem(path, 1, "RUN-1", f"Put this in a folder {FOLDER}EXP-YYYYMMDD-NN-slug/.")
    for folder, name in folders.items():
        plan = f"{folder}plan.md"
        text = (context.tree.text(plan) or "") if context.tree.has(plan) else ""
        if list(folders.values()).count(name) > 1:
            yield Problem(plan, 1, "RUN-1", f"The number {name} is used twice. Take the next free one.")
        elif not text.startswith(f"# {name}: "):
            yield Problem(plan, 1, "RUN-1", f"The plan must exist, and start with `# {name}: ` and the question.")
        else:
            yield name, folder, text


def _check_history(context: Context) -> Iterator[Problem]:
    for edit in context.edits(FOLDER):
        name = NAME.fullmatch(edit.path)
        wrong = _wrong_edit(edit, name["file"]) if name else None
        if wrong:
            yield edit.problem(*wrong)


def _check_forms(context: Context, name: str, folder: str, *, played: bool) -> Iterator[Problem]:
    for rule, wrong in _wrong_plan(context.tree.text(f"{folder}plan.md") or ""):
        yield Problem(f"{folder}plan.md", 1, rule, wrong)
    if context.tree.has(f"{folder}results.md"):
        for rule, wrong in _check_results(context, folder, name, played=played):
            yield Problem(f"{folder}results.md", 1, rule, wrong)


def check(context: Context) -> Iterator[Problem]:
    """Check each experiment, and what happened to the older records."""
    plans: dict[str, tuple[str, str]] = {}
    commits: dict[tuple[str, str], str] = {}
    for plan in _plans(context):
        if isinstance(plan, Problem):
            yield plan
        else:
            plans[plan[0]] = plan[1:]
    for match in read_matches(context):
        if isinstance(match, Problem):
            yield match
        else:
            path, commit = match
            _ = commits.setdefault((path.rpartition("/")[0] + "/", commit), path)
    for name, (folder, _) in plans.items():
        yield from _check_forms(context, name, folder, played=any(folder == place for place, _ in commits))
    for (folder, commit), path in commits.items():
        for rule, wrong in _check_commit(context, folder, commit, reviewed=True):
            yield Problem(path, 1, rule, wrong)
    yield from _check_attempts(plans)
    yield from _check_history(context)
