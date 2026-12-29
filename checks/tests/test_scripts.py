"""The accepted example of TypeScript passes every check that reads it."""

from pathlib import Path

import pytest

from checks import node
from checks.command import check_staged, main, run_checks
from checks.commands import ToolFailedError
from checks.registry import CHECKS
from repo import Repo, everything
from screens import APP, SCREEN, SCREEN_CODE, add_screens

READ_SCRIPTS = (
    *("layout", "languages", "size", "copies", "private", "exceptions", "imports"),
    *("typescript", "ts-lint", "ts-style", "tokens", "ts-dependencies", "tests"),
)


def test_the_example_is_accepted(repo: Repo) -> None:
    add_screens(repo)
    checks = [check for check in CHECKS if check.name in READ_SCRIPTS]
    assert run_checks(everything(repo), checks, print) == []


def test_the_quick_run_accepts_what_is_staged(repo: Repo) -> None:
    add_screens(repo)
    _ = repo.git("add", "--all")
    assert {problem.rule for problem in check_staged(repo.root, print)} <= {"WRI-3"}


def _refused(repo: Repo, *names: str) -> list[tuple[str, str]]:
    checks = [check for check in CHECKS if check.name in names]
    return [(problem.path, problem.rule) for problem in run_checks(everything(repo), checks, print)]


def test_a_third_copy_of_a_script_is_refused(repo: Repo) -> None:
    add_screens(repo)
    body = "".join(f"  total += values[{step}] ?? {step};\n" for step in range(8))
    code = f"export function add(values: number[]): number {{\n  let total = 0;\n{body}  return total;\n}}\n"
    for name in ("one", "two", "three"):
        repo.write(f"{APP}/{name}.ts", code)
    assert [rule for _, rule in _refused(repo, "copies")] == ["SHA-1"]


def test_comments_do_not_count_in_the_length_of_a_script(repo: Repo) -> None:
    long = "/*\n" + "why\n" * 600 + "*/\n" + "// and\n" * 100 + "export const one = 1;\n"
    add_screens(repo)
    repo.write(f"{APP}/long.ts", long)
    assert _refused(repo, "size") == []
    repo.write(f"{APP}/long.ts", long + 'export const url = "https://example.org";\n' * 500)
    assert _refused(repo, "size") == [(f"{APP}/long.ts", "SIZ-1")]


def test_an_exception_with_its_reason_is_accepted(repo: Repo) -> None:
    add_screens(repo)
    line = "// oxlint-disable-next-line no-debugger -- the window of the game has no other way\n"
    repo.write(f"{APP}/stop.ts", f"export function stop(): void {{\n  {line}  debugger;\n}}\n")
    assert _refused(repo, "exceptions", "ts-lint") == []


def test_the_command_formats_scripts(repo: Repo, monkeypatch: pytest.MonkeyPatch) -> None:
    add_screens(repo)
    repo.write(SCREEN, SCREEN_CODE.replace(";\n", "\n"))
    monkeypatch.chdir(repo.root)
    assert main(["--format"]) == 0
    assert (repo.root / SCREEN).read_text(encoding="utf-8") == SCREEN_CODE


def _installs(repo: Repo, monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    """Run the check `tests`, and give where it wanted the packages installed."""
    wanted: list[Path] = []
    monkeypatch.setattr(node, "install", wanted.append)
    _ = _refused(repo, "tests")
    return wanted


def test_python_alone_installs_nothing(repo: Repo, monkeypatch: pytest.MonkeyPatch) -> None:
    repo.write("package.json", "{}\n")
    repo.write("package-lock.json", "{}\n")
    repo.commit()
    repo.write("research/notes.md", "# Notes\n")
    repo.commit()
    assert _installs(repo, monkeypatch) == []
    repo.write("package.json", '{"private": true}\n')
    assert _installs(repo, monkeypatch) == [repo.root]


def test_a_lock_file_from_elsewhere_is_not_installed(repo: Repo) -> None:
    repo.write("package-lock.json", '{"packages": {"node_modules/a": {"resolved": "git+https://example.org/a"}}}\n')
    with pytest.raises(ToolFailedError, match="npm registry"):
        node.install(repo.root)


def test_the_style_sheets_of_installed_python_packages_are_left_alone(repo: Repo) -> None:
    add_screens(repo)
    repo.write(".gitignore", "node_modules/\n__pycache__/\n.venv/\n")
    repo.write(".venv/lib/package/style.css", "a{color:red !important}\n")
    assert _refused(repo, "ts-style") == []
