"""Examples for the checks on Python."""

from breaking.example import refused
from repo import PACKAGE, Repo

READER = "tools/scenarios/src/scenarios/reader.py"
END = 'return line.partition(" ")[0]\n'


def _add(repo: Repo, code: str, path: str = READER) -> None:
    repo.change(path, END, f"{END}\n\n{code}")


def _function(name: str, lines: list[str]) -> str:
    body = "".join(f"    {line}\n" for line in lines)
    return f'def {name}(number: int) -> int:\n    """Count."""\n{body}    return number\n'


@refused("LAY-1", "imports", "tools/ may not use projects/")
def tool_uses_project(repo: Repo) -> None:
    repo.package("projects/crucible", "")
    _add(repo, "import crucible\n")


@refused("LAY-1", "imports", "may not use research/")
def tool_uses_research(repo: Repo) -> None:
    _add(repo, "from research.analysis import mean\n")


@refused("LAY-1", "imports", "projects/ may not use checks/")
def project_uses_the_checks(repo: Repo) -> None:
    repo.package("checks", "")
    repo.write("checks/src/checks/size.py", "")
    repo.package("projects/crucible", "from checks import size\n")


@refused("LAY-1", "imports", "tools/ may not use cli/")
def tool_uses_the_command(repo: Repo) -> None:
    repo.package("cli", "")
    _add(repo, "import cli\n")


@refused("LAY-2", "imports", "Move the shared part to tools/")
def project_uses_project(repo: Repo) -> None:
    repo.package("projects/crucible", "")
    repo.package("projects/missions", "from crucible import arena\n")


@refused("LAY-3", "imports", "decision record")
def project_uses_the_brain(repo: Repo) -> None:
    repo.package("ai", "")
    repo.write("ai/src/brain/__init__.py", "")
    repo.package("projects/crucible", "import brain.orders\n")


@refused("LAY-3", "imports", "decision record")
def test_of_the_brain_uses_a_project(repo: Repo) -> None:
    repo.package("projects/crucible", "")
    repo.write("ai/tests/test_orders.py", "from crucible import arena\n")


@refused("SHA-1", "copies", "These lines are also at")
def third_copy(repo: Repo) -> None:
    lines = [f"number += {step} * number - len(str(number + {step}))" for step in range(8)]
    for name in ("one", "two", "three"):
        repo.write(f"tools/scenarios/src/scenarios/{name}.py", _function("count", lines))


@refused("SIZ-2", "python-style", "PLR0915")
def long_function(repo: Repo) -> None:
    _add(repo, _function("count", ["number += 1"] * 51))


@refused("SIZ-3", "python-style", "C901")
def many_paths(repo: Repo) -> None:
    _add(repo, _function("count", [f"if number == {case}:\n        number += 1" for case in range(11)]))


@refused("PY-1", "python-style", "ruff F401")
def unused_import(repo: Repo) -> None:
    repo.change(READER, '"""\n\n\ndef', '"""\n\nimport os\n\n\ndef')


@refused("PY-1", "python-style", "The format is not ours")
def other_format(repo: Repo) -> None:
    repo.change(READER, '(" ")', "(' ')")


@refused("PY-1", "python-style", "ruff invalid-syntax")
def broken_python(repo: Repo) -> None:
    _add(repo, "def (:\n")


@refused("PY-3", "python-style", "docstring")
def tool_without_docstring(repo: Repo) -> None:
    repo.change(READER, '    """Return the first word of a line."""\n', "")


@refused("PY-4", "python-style", "BLE001")
def catches_everything(repo: Repo) -> None:
    code = "try:\n    print(1)\nexcept Exception:\n    print(2)\n"
    _add(repo, code)


@refused("PY-4", "python-style", "B904")
def error_without_its_cause(repo: Repo) -> None:
    code = 'try:\n    print(1)\nexcept OSError:\n    raise ValueError("no file")\n'
    _add(repo, code)


@refused("PY-2", "python-types", "basedpyright")
def wrong_type(repo: Repo) -> None:
    repo.change(READER, "-> str:", "-> int:")


@refused("PY-2", "python-types", "reportMissingParameterType")
def no_type(repo: Repo) -> None:
    repo.change(READER, "line: str", "line")


@refused("CHK-4", "python-types", "reportUnnecessaryTypeIgnoreComment")
def type_exception_that_covers_nothing(repo: Repo) -> None:
    comment = "  # pyright: ignore[reportAny] it is needed\n"
    repo.change(READER, END, END.rstrip() + comment)


@refused("CHK-4", "python-style", "RUF100")
def exception_that_covers_nothing(repo: Repo) -> None:
    repo.change(READER, END, END.rstrip() + "  # noqa: F401 it is needed\n")


@refused("CHK-4", "exceptions", "reason")
def exception_without_reason(repo: Repo) -> None:
    _add(repo, "import os  # noqa: F401\n")


@refused("CHK-4", "exceptions", "exactly one rule")
def exception_for_two_rules(repo: Repo) -> None:
    _add(repo, "import os  # noqa: F401, E402 it is needed\n")


@refused("CHK-4", "exceptions", "exactly one rule")
def exception_for_every_type_rule(repo: Repo) -> None:
    _add(repo, "ONE: str = 1  # pyright: ignore\n")


@refused("CHK-4", "exceptions", "switches a tool")
def exception_for_a_whole_file(repo: Repo) -> None:
    _add(repo, "# ruff: noqa: F401 it is needed\n")


@refused("CHK-4", "exceptions", "with one rule and why")
def own_exception_without_reason(repo: Repo) -> None:
    _add(repo, "# check: allow SIZ-1\n")


@refused("CHK-4", "exceptions", "Remove the exception")
def own_exception_that_covers_nothing(repo: Repo) -> None:
    _add(repo, "# check: allow SIZ-1: it was long once\n")


# The tests of the checks hold the hooks (CHK-2) and an example for each rule (CHK-5). A failing test is refused.
@refused("TST-3", "tests", "This test fails", also=("CHK-2", "CHK-5"))
def failing_test(repo: Repo) -> None:
    repo.change("tools/scenarios/tests/test_reader.py", '== "two"', '== "three"')


@refused("TST-3", "tests", "90% is needed")
def changed_lines_without_test(repo: Repo) -> None:
    _add(repo, _function("count", ["number += 1"] * 9))


@refused("TST-3", "tests", "This test fails")
def failing_test_with_an_exception(repo: Repo) -> None:
    path = "tools/scenarios/tests/test_reader.py"
    repo.change(path, "from scenarios", "# check: allow TST-3: it fails today\nfrom scenarios")
    repo.change(path, '== "two"', '== "three"')


@refused("TST-3", "tests", "90% is needed")
def changed_lines_that_coverage_skips(repo: Repo) -> None:
    code = _function("count", ["number += 1"] * 9)
    _add(repo, code.replace("-> int:", "-> int:  # PRAGMA no cover", 1))


@refused("TST-3", "tests", "90% is needed")
def package_without_tests(repo: Repo) -> None:
    repo.package("tools/maps", "ONE = 1\nTWO = 2\n")


@refused("PY-2", "python-types", "basedpyright")
def wrong_type_with_our_exception(repo: Repo) -> None:
    repo.change(READER, "-> str:", "-> int:")
    repo.change(READER, END, END.rstrip() + "  # check: allow PY-2: it is needed\n")


@refused("CHK-4", "exceptions", "Only these have an exception")
def exception_for_a_rule_without_exceptions(repo: Repo) -> None:
    _add(repo, "# check: allow LAY-1: it is needed\n")


@refused("CHK-4", "exceptions", "[tool.ruff]")
def settings_in_a_package(repo: Repo) -> None:
    repo.write("tools/scenarios/pyproject.toml", PACKAGE.format(name="scenarios") + "[tool.ruff.lint]\nselect = []\n")
