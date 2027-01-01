"""No setting, comment or file switches a check off unseen."""

import json
import tomllib
from typing import cast

import pytest

from checks.command import run_checks
from checks.registry import CHECKS
from repo import ROOT, Repo, everything

READER = "tools/scenarios/src/scenarios/reader.py"
CODE_FOLDERS = ("tools/twin", "ai", "projects/twin", "research", "checks")
BAD_CODE = (
    '''"""Many mistakes."""

import os


def twin(number: int) -> str:
    """Return the wrong type."""
'''
    + "".join(f"    number += {step} * number - len(str(number + {step}))\n" for step in range(12))
    + "    return number\n"
)


def _refused(repo: Repo, *names: str) -> set[tuple[str, str]]:
    checks = [check for check in CHECKS if check.name in names]
    return {(problem.path, problem.rule) for problem in run_checks(everything(repo), checks, print)}


@pytest.mark.parametrize(
    "comment",
    [
        "# pragma" + ": no cover",
        "# PRAGMA" + " NO COVER",
        "#pragma" + ":no branch",
        "# jscpd" + ":ignore-start",
        "# isort" + ": skip_file",
        "# isort" + ":skip",
        "# isort" + ": off",
        "# ruff" + ": noqa",
        "# ruff" + ": isort: skip_file",
        "# ruff" + ": disable[F401]",
        "# flake8" + ": noqa",
        "# fmt" + ": off",
        "# yapf" + ": disable",
        "# type" + ": ignore[assignment]",
        "# pyright" + ": basic",
        "# mypy" + ": ignore-errors",
        "# pylint" + ": disable=all",
    ],
)
def test_switch_in_a_comment(repo: Repo, comment: str) -> None:
    repo.write(READER, f'"""Reading."""\n\nONE = 1  {comment}\n')
    assert _refused(repo, "exceptions") == {(READER, "CHK-4")}


def test_switch_for_copies_in_lua(repo: Repo) -> None:
    repo.write("projects/crucible/arena.lua", "-- jscpd" + ":ignore-start\n")
    assert _refused(repo, "exceptions") == {("projects/crucible/arena.lua", "CHK-4")}


@pytest.mark.parametrize("folder", ["", "tools/scenarios/", "tools/scenarios/src/scenarios/"])
def test_settings_files(repo: Repo, folder: str) -> None:
    names = [
        *(".jscpd.json", "pytest.ini", ".pytest.ini", "pytest.toml", "tox.ini", "setup.cfg", ".coveragerc", "uv.toml"),
        *("ruff.toml", ".ruff.toml", "pyrightconfig.json", ".basedpyright/baseline.json", ".betterleaks.toml"),
        *("vite.config.ts", ".gitleaksignore", ".git-blame-ignore-revs", "pyrefly.toml"),
    ]
    for name in names:
        repo.write(folder + name, "{}\n")
        repo.write(f"borrowed/letters/{name}", "{}\n")
    assert {path for path, _ in _refused(repo, "languages")} == {folder + name for name in names}


def test_bad_code_is_refused_in_every_folder(repo: Repo) -> None:
    """The settings are the real ones, so an exclude, omit or ignore for one of our folders fails here."""
    repo.commit()
    for folder in CODE_FOLDERS:
        repo.package(folder, BAD_CODE, name="twin")
        repo.write(f"{folder}/notes.md", "line\n" * 501)
    found = _refused(repo, "size", "copies", "python-style", "python-types", "tests")
    for folder in CODE_FOLDERS:
        code = f"{folder}/src/twin/__init__.py"
        assert {rule for path, rule in found if path == code} >= {"PY-1", "PY-2", "TST-3"}, folder
        assert (f"{folder}/notes.md", "SIZ-1") in found
    copies = {path for path, rule in found if rule == "SHA-1"}
    assert len(copies) == len(CODE_FOLDERS) - 2


def test_the_settings_leave_out_nothing_more() -> None:
    """Each entry here takes something out of a check. A new one needs a reason, and a review (REV-1)."""
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    tools = cast("dict[str, dict[str, object]]", tomllib.loads(text)["tool"])
    ruff, types = tools["ruff"], tools["basedpyright"]
    lint = cast("dict[str, object]", ruff["lint"])
    assert ruff["exclude"] == [".git", ".venv", "borrowed/*/**"]
    assert not ruff.keys() & {"extend-exclude", "per-file-target-version", "extend", "include", "format"}
    assert lint["ignore"] == ["D100", "D104", "D105", "D107", "TRY003"]
    assert lint["per-file-ignores"] == {"!tools/**": ["D"], "**/tests/**": ["D", "PLR2004"]}
    assert not lint.keys() & {"extend-ignore", "extend-per-file-ignores", "exclude"}
    assert types.keys() == {
        *("typeCheckingMode", "pythonVersion", "pythonPlatform", "exclude", "enableTypeIgnoreComments", "extraPaths"),
    }
    assert types["typeCheckingMode"] == "recommended"
    assert types["exclude"] == [".venv", "borrowed/*"]
    assert tools["coverage"] == {
        "run": {"relative_files": True},  # leaves nothing out: it only writes the names without the folder
        "report": {"exclude_lines": ["if TYPE_CHECKING:"]},
    }
    assert "deptry" not in tools


def test_the_settings_for_scripts_leave_out_nothing() -> None:
    """A rule that is off, or a folder that is left out, is a decision. It needs a review (REV-1)."""
    types = cast("dict[str, object]", json.loads((ROOT / "tsconfig.json").read_text(encoding="utf-8")))
    options = cast("dict[str, object]", types["compilerOptions"])
    assert options["strict"] is True
    assert options["noUncheckedIndexedAccess"] is True
    assert types["include"] == ["**/*.ts", "**/*.tsx"]
    assert types["exclude"] == ["node_modules", "borrowed"]
    lint = cast("dict[str, object]", json.loads((ROOT / ".oxlintrc.json").read_text(encoding="utf-8")))
    assert lint["ignorePatterns"] == ["borrowed/**", "node_modules/**"]
    rules = cast("dict[str, object]", lint["rules"])
    assert sorted(name for name, value in rules.items() if value == "off") == ["react/react-in-jsx-scope"]
    assert rules["typescript/no-explicit-any"] == "error"
    overrides = cast("list[dict[str, object]]", lint["overrides"])
    assert [(each["files"], sorted(cast("dict[str, object]", each["rules"]))) for each in overrides] == [
        (["tools/interface/src/**"], ["no-restricted-imports", "no-restricted-properties", "react/forbid-elements"]),
        (
            ["projects/*/src/door.ts", "projects/*/*/src/door.ts"],
            ["no-restricted-globals", "no-restricted-properties"],
        ),
    ]
    biome = cast("dict[str, object]", json.loads((ROOT / "biome.json").read_text(encoding="utf-8")))
    # dist is built from our sources, .venv holds installed packages. Git leaves both out, so no source can hide there.
    left_out = ["!**/borrowed", "!**/dist", "!**/node_modules", "!**/.venv"]
    assert biome["files"] == {"includes": ["**/*.ts", "**/*.tsx", "**/*.css", *left_out]}
    assert biome["linter"] == {"enabled": True, "rules": {"preset": "recommended"}}
    assert cast("dict[str, object]", biome["css"])["linter"] == {"enabled": True}
    assert "overrides" not in biome
    packages = cast("dict[str, object]", json.loads((ROOT / "package.json").read_text(encoding="utf-8")))
    ignored = ["@biomejs/biome", "oxlint", "oxlint-tsgolint"]
    assert packages["knip"] == {"workspaces": {".": {"ignoreDependencies": ignored, "ignoreBinaries": ["uv"]}}}
