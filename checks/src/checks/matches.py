"""RUN-4 and RUN-8: one line for each match, in the form of match.schema.json."""

import hashlib
import json
from collections.abc import Iterator
from typing import TypedDict, cast

import fastjsonschema

from checks.context import Context
from checks.problem import Problem
from checks.settings import MATCHES

SCHEMA = "standards/templates/match.schema.json"
EMPTY_FILE = hashlib.sha256().hexdigest()
PROOFS = (".aoe2record", ".xsdat")  # a recording, and a file that a script of the game writes
PICTURES = (".png", ".jpg")  # a page of the game can look the same after two matches


class _Match(TypedDict):
    plan: str
    result: int | str
    files: dict[str, str]


def read_matches(context: Context) -> Iterator[tuple[str, str] | Problem]:
    """Give the file and the plan commit of each good line, and a problem for each other line.

    The quick run reads only the files that are staged.
    """
    unread = context.settled if context.staged else frozenset[str]()
    paths = [path for path in context.tree.files if MATCHES.fullmatch(path) and path not in unread]
    if not paths:
        return
    validate = fastjsonschema.compile(cast("dict[str, object]", json.loads(context.tree.text(SCHEMA) or "")))
    places: dict[str, str] = {}
    for path in paths:
        for number, line in enumerate((context.tree.text(path) or "").splitlines(), start=1):
            try:
                match = cast("_Match", validate(json.loads(line)))
            except (json.JSONDecodeError, fastjsonschema.JsonSchemaValueException) as error:
                rule = "RUN-8" if "data.files" in str(error) else "RUN-4"
                yield Problem(path, number, rule, f"This line does not follow {SCHEMA}: {error}.")
                continue
            files = {file for name, file in match["files"].items() if not name.endswith(PICTURES)} - {EMPTY_FILE}
            proven = any(name.endswith(PROOFS) and file != EMPTY_FILE for name, file in match["files"].items())
            if not proven and match["result"] != "void":
                yield Problem(path, number, "RUN-8", "A match that counts names a recording or a file of its script.")
            known = next((places[file] for file in files if file in places), None)
            if known:
                yield Problem(path, number, "RUN-4", f"A file of this match already belongs to the match in {known}.")
            places |= dict.fromkeys(files, f"{path}:{number}")
            yield path, match["plan"]
