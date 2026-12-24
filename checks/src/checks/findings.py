"""FND-1 to FND-4: the form of a finding, and that its claim stays as it was."""

import re
from collections.abc import Iterator

from checks.context import Context, Edit
from checks.problem import Problem
from checks.records import LINK, Field, has_part, part, split_list, values, without, wrong_lines
from checks.tree import Tree

FOLDER = "research/findings/"
README = f"{FOLDER}README.md"
NAME = re.compile(rf"{FOLDER}(?P<id>F-\d{{4}})-[a-z0-9-]+\.md")
BUILD = r"\d+(?:\.\d+)*"
CURRENT_BUILD = re.compile(rf"^Current build: (?P<build>unknown|{BUILD})$", re.MULTILINE)
RECHECK = re.compile(rf"- (?P<build>{BUILD}): {LINK}")
FIELDS = (
    Field(
        "Status",
        "FND-2",
        r"proposed|current|(superseded|refuted) by F-\d{4}",
        "proposed, current, superseded by F-NNNN or refuted by F-NNNN",
    ),
    Field("Confidence", "FND-4", "high|moderate|low|very-low", "high, moderate, low or very-low"),
    Field(
        "Game",
        "FND-3",
        rf"none|(aoe2-de|return-of-rome) {BUILD}",
        "aoe2-de or return-of-rome and the build, or none when it is not about a game",
    ),
)


def _check_form(finding: str, text: str, ids: list[str]) -> Iterator[tuple[str, str]]:
    if not re.match(rf"# {finding}: \w", text):
        yield "FND-1", f"The first line must be `# {finding}: ` and the claim."
    if ids.count(finding) > 1:
        yield "FND-1", f"The number {finding} is used twice. Take the next free one."
    yield from wrong_lines(text, FIELDS)
    if not re.search(LINK, part(text, "Evidence")):
        yield "FND-1", "Under `## Evidence`, say what was seen, with a link to the experiment, note or source."
    if not part(text, "Limits"):
        yield "FND-1", "Under `## Limits`, say where this is not known to hold."
    newer = values(text).get("Status", "").partition(" by ")[2]
    if newer and (newer not in ids or newer == finding):
        yield "FND-2", f"There is no other finding {newer}."
    if not has_part(text, "Rechecks") or not all(map(RECHECK.fullmatch, split_list(text, "Rechecks")[1])):
        yield "FND-3", "End with `## Rechecks`. Each line there is `- build: ` and a link to what was tested."


def _wrong_edit(edit: Edit) -> str | None:
    old, new = values(edit.old), values(edit.new)
    if old.get("Status") == "proposed":
        return None
    (old_claim, old_rechecks), (new_claim, new_rechecks) = (
        split_list(without(text, "Status", "Confidence"), "Rechecks") for text in (edit.old, edit.new)
    )
    if old_claim != new_claim or not old_rechecks <= new_rechecks or new.get("Status") == "proposed":
        return "A finding is never rewritten or removed. Write a new one that supersedes or refutes it."
    if old.get("Status") != "current" and new.get("Status") == "current":
        return "A finding that was replaced does not come back. Write a new one."
    if old.get("Confidence") != new.get("Confidence") and old_rechecks == new_rechecks:
        return "The confidence changes only together with a new line under Rechecks."
    return None


def _findings(tree: Tree) -> dict[str, str]:
    """Return the text of each finding by its path."""
    return {path: tree.text(path) or "" for path in tree.files if NAME.fullmatch(path)}


def _current_build(tree: Tree) -> str | None:
    match = CURRENT_BUILD.search(tree.text(README) or "") if tree.has(README) else None
    return match["build"] if match else None


def to_recheck(tree: Tree) -> list[str]:
    """Name each current finding about a game that was not tested on the current build."""
    build = _current_build(tree)
    found: list[str] = []
    for path, text in _findings(tree).items():
        lines = values(text)
        tested = lines.get("Game", "none").partition(" ")[2]
        rechecks = map(RECHECK.fullmatch, split_list(text, "Rechecks")[1])
        if tested and lines.get("Status") == "current" and build not in {tested, *(m["build"] for m in rechecks if m)}:
            found.append(f"{path}: tested on {tested}, and the current build is {build}")
    return found


def check(context: Context) -> Iterator[Problem]:
    """Check the form of each finding, and what happened to the older ones."""
    tree = context.tree
    for path in tree.files:
        if path.startswith(FOLDER) and path != README and not NAME.fullmatch(path):
            yield Problem(path, 1, "FND-1", "Name a finding F-NNNN-claim.md, with small letters and hyphens.")
    texts = _findings(tree)
    ids = [match["id"] for match in map(NAME.fullmatch, texts) if match]
    for finding, (path, text) in zip(ids, texts.items(), strict=True):
        for rule, wrong in _check_form(finding, text, ids):
            yield Problem(path, 1, rule, wrong)
    has_game = any(values(text).get("Game", "none") != "none" for text in texts.values())
    if has_game and _current_build(tree) in {None, "unknown"}:
        yield Problem(README, 1, "FND-3", "Write the line `Current build: ` with the build of the installed game.")
    for edit in context.edits(FOLDER):
        wrong = _wrong_edit(edit) if NAME.fullmatch(edit.path) else None
        if wrong:
            yield edit.problem("FND-2", wrong)
