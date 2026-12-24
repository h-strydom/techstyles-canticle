"""RUN-4 and RUN-8: one line for each match, in the form of match.schema.json."""

import json
from collections.abc import Iterator
from typing import cast

import fastjsonschema

from checks.context import Context
from checks.problem import Problem
from checks.settings import MATCHES

SCHEMA = "standards/templates/match.schema.json"


def read_matches(context: Context) -> Iterator[tuple[str, str] | Problem]:
    """Give the file and the plan commit of each good line, and a problem for each other line."""
    paths = [path for path in context.tree.files if MATCHES.fullmatch(path)]
    if not paths:
        return
    validate = fastjsonschema.compile(cast("dict[str, object]", json.loads(context.tree.text(SCHEMA) or "")))
    for path in paths:
        seen: set[str] = set()
        for number, line in enumerate((context.tree.text(path) or "").splitlines(), start=1):
            try:
                match = cast("dict[str, object]", validate(json.loads(line)))
            except (json.JSONDecodeError, fastjsonschema.JsonSchemaValueException) as error:
                rule = "RUN-8" if "data.files" in str(error) else "RUN-4"
                yield Problem(path, number, rule, f"This line does not follow {SCHEMA}: {error}.")
                continue
            if line in seen:
                yield Problem(path, number, "RUN-4", "This match stands here twice. It counts once.")
            seen.add(line)
            yield path, str(match["plan"])
