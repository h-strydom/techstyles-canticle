"""The accepted example of TypeScript passes every check that reads it."""

import subprocess
from pathlib import Path

import pytest

from checks import catalogue_command, node
from checks.command import check_staged, main, run_checks
from checks.commands import ToolFailedError
from checks.registry import CHECKS
from repo import Repo, everything
from screens import APP, SCREEN, SCREEN_CODE, add_screens

READ_SCRIPTS = (
    *("layout", "languages", "size", "copies", "private", "exceptions", "imports"),
    *("typescript", "ts-lint", "ts-style", "tokens", "ts-dependencies", "tests"),
    *("catalogue", "pages", "borrowed"),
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


def test_a_picture_of_the_games_is_imported_by_its_path(repo: Repo) -> None:
    add_screens(repo)
    art = '"../../../borrowed/game-art/civs/franks.webp"'
    repo.write(f"{APP}/art.ts", f"export {{ default as franks }} from {art};\n")
    assert _refused(repo, "imports") == []
    repo.write(f"{APP}/art.ts", f"export {{ default as franks }} from {art.replace('.webp', '.ts')};\n")
    assert _refused(repo, "imports") == [(f"{APP}/art.ts", "LAY-7")]


def test_the_letters_of_the_screens_are_loaded_by_their_path(repo: Repo) -> None:
    add_screens(repo)
    sheet = f"{APP}/letters.css"
    font = "../../../borrowed/tex-gyre-pagella/texgyrepagella-regular.otf"
    repo.write(sheet, f'@font-face {{\n  src: url("{font}");\n}}\n')
    assert _refused(repo, "imports") == []
    for other in (font.replace(".otf", ".ts"), font.replace("tex-gyre-pagella", "other")):
        repo.write(sheet, f'@font-face {{\n  src: url("{other}");\n}}\n')
        assert _refused(repo, "imports") == [(sheet, "LAY-7")]


def test_a_project_has_its_own_colours_and_its_page_is_the_one_shown(repo: Repo) -> None:
    add_screens(repo)
    assert catalogue_command.page_folder(repo.root) == "tools/interface/src/catalogue/"
    repo.write(f"{APP}/tokens.css", ":root {\n  --flag: #ff0000;\n}\n")
    assert _refused(repo, "tokens") == []
    repo.write(f"{APP}/catalogue/index.html", "")
    assert catalogue_command.page_folder(repo.root) == f"{APP}/catalogue/"


def test_the_command_serves_the_catalogue(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    started: list[list[str]] = []

    def serve(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        started.append(command)
        return subprocess.CompletedProcess(command, 0)

    def command(_: Path, *arguments: str) -> list[str]:
        return list(arguments)

    monkeypatch.setattr(node, "command", command)
    monkeypatch.setattr(subprocess, "run", serve)
    assert catalogue_command.main(["--port", "4000"]) == 0
    assert started[0][-2:] == ["--port", "4000"]

    def stopped(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        raise KeyboardInterrupt

    monkeypatch.setattr(subprocess, "run", stopped)
    assert catalogue_command.main([]) == 0

    def no_packages(*_: object) -> list[str]:
        raise ToolFailedError("no packages")

    monkeypatch.setattr(node, "command", no_packages)
    assert catalogue_command.main([]) == 2
    assert "no packages" in capsys.readouterr().out


def test_the_style_sheets_of_installed_python_packages_are_left_alone(repo: Repo) -> None:
    add_screens(repo)
    repo.write(".gitignore", "node_modules/\n__pycache__/\n.venv/\n")
    repo.write(".venv/lib/package/style.css", "a{color:red !important}\n")
    assert _refused(repo, "ts-style") == []


SWITCHED_OFF = (
    'test.skipIf(true)("a", one);',
    'test.runIf(false)("b", one);',
    'it.fails("c", one);',
    'test.concurrent.fails("d", one);',
    'test("e", { skip: true }, one);',
    'it("f", { timeout: 9, todo: true }, one);',
    'describe("g", { "only": true }, group);',
    'test.each([1])("h", { fails: true }, one);',
    'test("i", { skip }, one);',
    'describe.skipIf(process.platform === "win32")("j", group);',
    'test["skip"]("z", one);',
    'const own = test.extend({});\nown.skipIf(true)("k", one);',
)
STILL_RUNS = (
    'test("skip: true", one);',
    'test("n", { timeout: 9 }, () => expect({ skip: true, only: 1 }).toBeDefined());',
    '// test.skipIf(true)("o", one);',
    'test("test.fails(", one);',
    'test.each([{ skip: 1 }])("p", one);',
    "expect(rows.only).toBe(list.skip(1));",
    "core.fails();",
    "rows.map(({ skip }) => skip);",
)


def test_every_way_to_switch_off_a_script_test_is_refused(repo: Repo) -> None:
    add_screens(repo)
    path = "projects/crucible/tests/off.test.ts"
    lines = "\n".join([*SWITCHED_OFF, *STILL_RUNS]).split("\n")
    repo.write(path, "\n".join(lines) + "\n")
    checks = [check for check in CHECKS if check.name == "ts-lint"]
    found = {
        p.line
        for p in run_checks(everything(repo), checks, print)
        if p.path == path and "switches a test off" in p.message
    }
    off = {number for number, line in enumerate(lines, 1) if any(line in case.split("\n") for case in SWITCHED_OFF)}
    assert off - found == {lines.index("const own = test.extend({});") + 1}
    assert found - off == set()
