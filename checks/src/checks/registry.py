"""The list of all checks. The rules in standards/ name them, and the check `rules` compares both."""

from checks import (
    agents_file,
    borrowed,
    catalogue,
    commits,
    controls,
    copies,
    decisions,
    dependencies,
    exceptions,
    experiments,
    findings,
    imports,
    languages,
    layout,
    links,
    pages,
    private,
    python_style,
    python_types,
    rules,
    secrets,
    size,
    tested,
    tokens,
    ts_dependencies,
    ts_lint,
    ts_style,
    typescript,
)
from checks.context import Check

# Each option of the command, with its help text.
OPTIONS = {
    "--staged": "only the quick checks, on what is staged. The hook before a commit uses this",
    "--message": "only the message in this file. The hook for the message uses this",
    "--recheck": "list the findings that were not tested on the current build of the game",
    "--format": "put TypeScript and CSS in our format",
    "--setup": "set up the commit hooks and `git take` in this copy, once",
}

# No file of these languages is accepted yet, so nothing can break these rules.
LOCKED_RULES = frozenset({"RS-1", "RS-2", "RS-3"})

CHECKS = (
    Check("layout", frozenset({"LAY-6", "CHK-1"}), layout.check),
    Check("languages", LOCKED_RULES | {"PY-1", "UI-7", "CHK-1", "CHK-4", "BOR-5", "RUN-8"}, languages.check),
    Check("size", frozenset({"SIZ-1", "SIZ-4", "CHK-3"}), size.check),
    Check("copies", frozenset({"SHA-1"}), copies.check),
    Check("commits", frozenset({"COM-1", "COM-2", "TST-1"}), commits.check),
    Check("private", frozenset({"COM-7"}), private.check),
    Check("secrets", frozenset({"COM-7"}), secrets.check),
    Check("borrowed", frozenset({"BOR-1", "BOR-2", "BOR-3", "BOR-5", "BOR-7"}), borrowed.check),
    Check("decisions", frozenset({"DEC-2", "DEC-3"}), decisions.check),
    Check("findings", frozenset({"FND-1", "FND-2", "FND-3", "FND-4"}), findings.check),
    Check(
        "experiments",
        frozenset({"RES-1", "RES-2", "RES-3", "RUN-1", "RUN-2", "RUN-3", "RUN-4", "RUN-8", "FND-5"}),
        experiments.check,
    ),
    Check("rules", frozenset({"WRI-2", "WRI-3"}), rules.check),
    Check("links", frozenset({"WRI-2"}), links.check),
    Check("agents-file", frozenset({"WRI-4"}), agents_file.check),
    Check("exceptions", frozenset({"CHK-4"}), exceptions.check),
    Check("python-style", frozenset({"PY-1", "PY-3", "PY-4", "SIZ-2", "SIZ-3", "CHK-4"}), python_style.check),
    Check("python-types", frozenset({"PY-2", "CHK-4"}), python_types.check, quick=False),
    Check("typescript", frozenset({"UI-5", "CHK-4"}), typescript.check, quick=False),
    Check(
        "ts-lint",
        frozenset(
            {"UI-1", "UI-3", "UI-4", "UI-5", "UI-6", "UI-7", "SIZ-2", "SIZ-3", "LAY-9", "TST-6", "CHK-4"},
        ),
        ts_lint.check,
    ),
    Check("ts-style", frozenset({"UI-7"}), ts_style.check),
    Check("controls", frozenset({"UI-1"}), controls.check),
    Check("tokens", frozenset({"UI-3"}), tokens.check),
    Check("catalogue", frozenset({"UI-2"}), catalogue.check),
    Check("pages", frozenset({"UI-9"}), pages.check),
    Check("ts-dependencies", frozenset({"LAY-7", "UI-8", "CHK-4"}), ts_dependencies.check, quick=False),
    Check("imports", frozenset({"LAY-1", "LAY-2", "LAY-3", "LAY-7"}), imports.check),
    Check("dependencies", frozenset({"LAY-7", "PY-5"}), dependencies.check, quick=False),
    Check("tests", frozenset({"TST-3", "TST-6", "CHK-2", "CHK-5"}), tested.check, quick=False),
)
