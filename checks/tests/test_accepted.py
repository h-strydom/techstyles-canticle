"""What the checks must let through."""

from pathlib import Path

import pytest

from checks.command import run_checks
from checks.commands import ToolFailedError
from checks.copies import check as check_copies
from checks.private import private_details
from checks.registry import CHECKS
from checks.tested import base_of_the_change
from invented import add_records
from repo import CLEAN, DECISION, TRAILER, Repo, clean_repo, everything

READER = "tools/scenarios/src/scenarios/reader.py"
LETTERS = "borrowed/letters"


def _problems(repo: Repo, *names: str) -> list[str]:
    checks = [check for check in CHECKS if not names or check.name in names]
    return [str(problem) for problem in run_checks(everything(repo), checks, print)]


@pytest.mark.parametrize("line_ending", ["\n", "\r\n"], ids=["LF", "CRLF"])
def test_clean_repository_passes_every_check(tmp_path: Path, line_ending: str) -> None:
    repo = clean_repo(tmp_path / "with a space", line_ending)
    add_records(repo)
    assert (b"\r\n" in (repo.root / READER).read_bytes()) == (line_ending == "\r\n")
    assert _problems(repo) == []


def test_ignored_files_are_left_alone(repo: Repo) -> None:
    repo.write(".gitignore", "scripts/\n.env\n")
    repo.write("scripts/run.rs", "fn main() {}\n")
    repo.write(".env", "PASSWORD=" + "x7Gq2Lm9Zt4Rw8Ks3\n")
    assert _problems(repo, "layout", "languages", "secrets") == []


@pytest.mark.parametrize("name", ["attack.per", "arena.rms", "mission.xs", "orders.lua"])
def test_game_scripts_may_be_long(repo: Repo, name: str) -> None:
    repo.write(f"projects/crucible/{name}", "x\n" * 2000)
    assert _problems(repo, "size", "languages") == []


def test_a_computer_player_has_an_empty_file_for_its_name(repo: Repo) -> None:
    repo.write("ai/idle/Idle.ai", "")
    assert _problems(repo, "size", "languages") == []
    repo.write("ai/idle/Idle.ai", "(defrule (true) => (do-nothing))\n")
    (problem,) = _problems(repo, "languages")
    assert "empty" in problem


def test_a_list_of_literature_is_read_as_text(repo: Repo) -> None:
    repo.write("research/literature/works.bib", "@book{one,\n  title = {One},\n}\n")
    assert _problems(repo) == []
    repo.write("research/literature/works.bib", "@book{one,\n  note = {ann@" + "letters.org},\n}\n")
    assert len(_problems(repo, "private")) == 1


def test_blank_lines_and_comments_do_not_count(repo: Repo) -> None:
    repo.write(READER, '"""Numbers."""\n' + "# one\n\nONE = 1  # one\n" * 499)
    assert _problems(repo, "size") == []


def test_an_exception_with_a_reason_is_accepted(repo: Repo) -> None:
    repo.write(READER, "# check: allow SIZ-1: a table that cannot be split\n" + "ONE = 1\n" * 501)
    assert _problems(repo, "size", "exceptions") == []


def test_an_exception_far_from_its_line_does_not_count(repo: Repo) -> None:
    address = "192.168" + ".0.5"
    repo.write("research/notes.md", f"<!-- check: allow COM-7/details: an invented address -->\n\n{address}\n")
    assert len(_problems(repo, "private")) == 2
    repo.write("research/notes.md", f"{address} <!-- check: allow COM-7/details: an invented address -->\n")
    assert _problems(repo, "private") == []
    repo.commit(f"docs(research): add notes\n\nThey help.\n\n{TRAILER}\n")
    assert _problems(repo, "private") == []


def test_an_exception_inside_a_string_is_not_one(repo: Repo) -> None:
    repo.write(READER, 'TEXT = "# check: allow SIZ-1"\nMORE = "# noqa"\n')
    assert _problems(repo, "exceptions") == []


def test_a_second_copy_is_fine(repo: Repo) -> None:
    code = "".join(f"number_{step} = {step} * len(str({step} + 1))\n" for step in range(12))
    for name in ("one", "two"):
        repo.write(f"tools/scenarios/src/scenarios/{name}.py", code)
    assert list(check_copies(everything(repo))) == []


def test_a_newer_version_of_a_borrowed_file(repo: Repo) -> None:
    repo.write(f"{LETTERS}/letters.txt", "a b c d\n")
    repo.change(f"{LETTERS}/ORIGIN.md", "Version: 1", "Version: 2")
    assert _problems(repo, "borrowed") == []
    repo.commit()
    assert _problems(repo, "borrowed") == []


def test_missions_of_the_original_without_an_ai(repo: Repo) -> None:
    folder = "borrowed/aoe1-de"
    repo.write(f"{folder}/LICENSE.md", "The notice.\n")
    repo.write(f"{folder}/ORIGIN.md", "Source: the game\nVersion: 1\nDate: 2026-01-02\n")
    repo.write(
        f"{folder}/missions/raid-1.json",
        '{"title": "A Raid", "width": 200, "height": 1, "terrain": ["' + "00" * 200 + '"]}\n',
    )
    repo.write(f"{folder}/voices/70010.mp3", "ID3 and a sound\n")
    repo.write(f"{folder}/maps/raid-1.webp", "RIFF1234WEBP\n")
    assert _problems(repo, "borrowed") == []


def test_a_borrowed_file_keeps_its_own_style(repo: Repo) -> None:
    repo.write(f"{LETTERS}/utils/run.py", "import os,sys\nx = 'a'\n" + "print( 1 )\n" * 900)
    repo.write(f"{LETTERS}/main.rs", "fn main() {}\n")
    assert _problems(repo) == []


def test_one_more_file_of_the_same_version(repo: Repo) -> None:
    repo.write(f"{LETTERS}/more.txt", "e f\n")
    repo.change(f"{LETTERS}/ORIGIN.md", "2026-01-02", "2026-01-03")
    repo.commit()
    assert _problems(repo, "borrowed") == []


def test_two_packages_with_the_same_test_names(repo: Repo) -> None:
    for path, text in CLEAN.items():
        if path.startswith("tools/scenarios/"):
            repo.write(path.replace("scenarios", "maps"), text.replace("scenarios", "maps"))
    repo.change("pyproject.toml", "extraPaths = [", 'extraPaths = ["tools/maps/src", ')
    repo.write(
        "tools/maps/src/maps/reader.py", CLEAN["tools/scenarios/src/scenarios/reader.py"].replace("scenario", "map")
    )
    assert _problems(repo) == []
    repo.change("tools/maps/tests/test_reader.py", '== "two"', '== "three"')
    (failure,) = _problems(repo, "tests")
    assert failure.startswith("tools/maps/tests/test_reader.py:1: TST-3")
    repo.change("tools/scenarios/tests/test_reader.py", '== "two"', '== "three"')
    assert [failure.partition("/tests/")[0] for failure in _problems(repo, "tests")] == [
        "tools/maps",
        "tools/scenarios",
    ]
    # Pytest itself breaks in one package. The failure in the other must still be read.
    repo.write("tools/maps/tests/conftest.py", "raise SystemExit(3)\n")
    with pytest.raises(ToolFailedError) as stopped:
        _ = _problems(repo, "tests")
    assert "in tools/maps/" in str(stopped.value)
    assert "tools/scenarios/tests/test_reader.py: This test fails" in str(stopped.value)


def test_a_test_sees_no_repository_and_no_settings_of_git(
    repo: Repo, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """In the hook before a push, git names its repository. A test once wrote into that one."""
    settings = tmp_path / "gitconfig"
    _ = settings.write_text("[user]\n\tname = Someone\n", encoding="utf-8")
    monkeypatch.setenv("GIT_DIR", str(repo.root / ".git"))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(settings))
    path = "tools/scenarios/tests/test_reader.py"
    repo.change(path, "from scenarios", "import os\nfrom pathlib import Path\n\nfrom scenarios")
    end = '    assert first_word("two words") == "two"\n'
    seen = ['"GIT_DIR" not in os.environ', 'not Path(os.environ["GIT_CONFIG_GLOBAL"]).read_text(encoding="utf-8")']
    repo.change(path, end, end + "".join(f"    assert {each}\n" for each in seen))
    assert _problems(repo, "tests") == []


def test_borrowed_tests_are_not_run(repo: Repo) -> None:
    repo.write(f"{LETTERS}/tests/test_letters.py", "def test_letters():\n    assert False\n")
    assert _problems(repo, "tests") == []


def test_a_newer_record_supersedes_an_old_one(repo: Repo) -> None:
    repo.write("standards/decisions/0002-two.md", DECISION.replace("0001", "0002").replace("accepted", "proposed"))
    repo.commit()
    repo.change("standards/decisions/0002-two.md", "We use one.", "We use two.")
    repo.change("standards/decisions/0001-one-repository.md", "accepted", "superseded by 0002")
    repo.commit()
    assert _problems(repo, "decisions") == []


def test_a_merge_commit_needs_no_body(repo: Repo) -> None:
    _ = repo.git("switch", "--quiet", "--create", "work")
    repo.commit()
    _ = repo.git("switch", "--quiet", "main")
    _ = repo.git("merge", "--quiet", "--no-ff", "--message", "Merge branch 'work'", "work")
    assert _problems(repo, "commits") == []


def test_the_merge_message_of_github(repo: Repo) -> None:
    _ = repo.git("switch", "--quiet", "--create", "work")
    repo.commit()
    _ = repo.git("switch", "--quiet", "main")
    message = "Merge pull request #12 from someone/work\n\nRead a scenario"
    _ = repo.git("merge", "--quiet", "--no-ff", "--message", message, "work")
    assert _problems(repo, "commits") == []


def test_a_fix_with_a_test(repo: Repo) -> None:
    repo.write("tools/scenarios/tests/test_empty.py", "")
    repo.commit(f"fix(tools/scenarios): read empty lines\n\nThey stopped it.\n\n{TRAILER}\n")
    assert _problems(repo, "commits") == []


def test_changed_lines_are_compared_with_main(repo: Repo) -> None:
    first = repo.git("rev-parse", "HEAD")
    assert base_of_the_change(repo.root) == "HEAD"
    repo.commit()
    assert base_of_the_change(repo.root) == "HEAD^1"
    main = repo.git("rev-parse", "HEAD")
    _ = repo.git("switch", "--quiet", "--create", "work")
    repo.commit()
    assert base_of_the_change(repo.root) == main != first


@pytest.mark.parametrize(
    "text",
    [
        "Co-Authored-By: Someone <noreply@anthropic.com>",
        "12345+someone@users.noreply.github.com",
        "someone@example.org",
        "game build 101.102.30274.0 and version 10.4.2",
        "127.0.0.1 and http://localhost:8000/",
        "https://example.org/home/features",
        "C:\\Program Files (x86)\\Steam",
        "at 12:40:55 and a::b",
        r"re.compile(r'\\w\\n')",
        "/home/<name>/games",
        "C:/Windows/System32 and D:/SteamLibrary/game",
        "https://example.org/a/personal/page",
    ],
)
def test_public_text_is_not_private(text: str) -> None:
    assert list(private_details(text)) == []


@pytest.mark.parametrize(
    "parts",
    [
        ("/c/Us", "ers/Someone"),
        ("/run/me", "dia/someone"),
        ("/var/ho", "me/someone"),
        ("N:/pers", "onal/notes"),
        ("n:\\stuff\\Docu", "ments"),
        ("D:\\Priv", "ate\\games"),
    ],
    ids="".join,
)
def test_private_paths(parts: tuple[str, str]) -> None:
    assert list(private_details(f"It is in {''.join(parts)}/x today.")) == ["a private path"]
