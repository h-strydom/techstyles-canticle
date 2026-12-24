"""Examples for the checks that look at any file."""

import os

from breaking.example import refused
from repo import PACKAGE, TRAILER, Repo

LONG = "".join(f"line {number}\n" for number in range(501))


@refused("LAY-6", "layout", "top folder scripts/")
def new_top_folder(repo: Repo) -> None:
    repo.write("scripts/notes.md", "# Notes\n")


@refused("LAY-6", "layout", "The folder name utils")
def folder_named_utils(repo: Repo) -> None:
    repo.write("tools/utils/README.md", "# Many things\n")


@refused("CHK-1", "layout", "Use a real file")
def symbolic_link(repo: Repo) -> None:
    # Written straight into git, because Windows may refuse to make a link.
    target = repo.git("hash-object", "-w", "AGENTS.md")
    _ = repo.git("update-index", "--add", "--cacheinfo", f"120000,{target},CLAUDE.md")


@refused("RS-1", "languages", "standards/rust.md")
@refused("RS-2", "languages", "standards/rust.md", reports="RS-1")
@refused("RS-3", "languages", "standards/rust.md", reports="RS-1")
def rust_without_checks(repo: Repo) -> None:
    repo.write("tools/scenarios/src/lib.rs", "fn main() {}\n")


@refused("UI-1", "languages", "standards/react.md")
@refused("UI-2", "languages", "standards/react.md", reports="UI-1")
@refused("UI-3", "languages", "standards/react.md", reports="UI-1")
@refused("UI-4", "languages", "standards/react.md", reports="UI-1")
def interface_without_checks(repo: Repo) -> None:
    repo.write("projects/crucible/src/App.tsx", "export const App = () => <button>Go</button>;\n")


@refused("UI-5", "languages", "standards/react.md")
def typescript_without_checks(repo: Repo) -> None:
    repo.write("tools/scenarios/src/index.ts", "export const one = 1;\n")


@refused("PY-1", "languages", "a Python notebook")
def notebook(repo: Repo) -> None:
    repo.write("research/analysis.ipynb", "{}\n")


@refused("CHK-1", "languages", "no file ending")
def program_without_ending(repo: Repo) -> None:
    repo.write("tools/scenarios/start", "#!/bin/sh\necho hello\n")


@refused("SIZ-1", "size", "501 lines and the limit is 500")
def long_file(repo: Repo) -> None:
    repo.write("research/notes.md", LONG)


@refused("SIZ-1", "size", "limit is 800")
def long_test(repo: Repo) -> None:
    repo.write("tools/scenarios/tests/test_long.py", "assert True\n" * 801)


@refused("SIZ-4", "size", "limit is 500", reports="SIZ-1")
def generated_file_that_is_not_in_the_list(repo: Repo) -> None:
    repo.write("tools/scenarios/names.json", "[\n" + "1,\n" * 500 + "1\n]\n")


@refused("CHK-3", "size", "limit is 500", reports="SIZ-1")
def long_prototype(repo: Repo) -> None:
    repo.write("projects/crucible/prototype/plan.md", LONG)


@refused("BOR-1", "borrowed", "a folder for its origin")
def borrowed_file_without_folder(repo: Repo) -> None:
    repo.write("borrowed/map.txt", "x\n")


@refused("BOR-1", "borrowed", "`Version: ...`")
def borrowed_without_version(repo: Repo) -> None:
    repo.change("borrowed/letters/ORIGIN.md", "Version: 1\n", "")


@refused("BOR-2", "borrowed", "no licence file")
def borrowed_without_licence(repo: Repo) -> None:
    repo.remove("borrowed/letters/LICENSE")


@refused("BOR-3", "borrowed", "never edited")
def edited_borrowed_file(repo: Repo) -> None:
    repo.write("borrowed/letters/letters.txt", "a b c d\n")


@refused("BOR-3", "borrowed", "never edited")
def committed_edit_of_a_borrowed_file(repo: Repo) -> None:
    repo.write("borrowed/letters/letters.txt", "a b c d\n")
    repo.commit()


@refused("COM-7", "private", "an email address")
def email_address(repo: Repo) -> None:
    repo.write("research/notes.md", "Ask someone" + "@mail.test about it.\n")


@refused("COM-7", "private", "a home network address")
def network_address(repo: Repo) -> None:
    repo.write("research/notes.md", "The game runs on 192.168" + ".0.5 today.\n")


@refused("COM-7", "private", "a private path")
def home_folder(repo: Repo) -> None:
    repo.write("research/notes.md", "It is in /home" + "/someone/games.\n")


@refused("COM-7", "private", "a private path")
def windows_home_folder(repo: Repo) -> None:
    repo.write("research/notes.md", "It is in C:\\Users" + "\\Someone\\Games.\n")


@refused("COM-7", "private", "a private link")
def private_link(repo: Repo) -> None:
    repo.write("research/notes.md", "See http://" + "tracker.lan/7 for more.\n")


@refused("COM-7", "private", "This commit adds a private path")
def private_path_that_a_later_commit_removed(repo: Repo) -> None:
    home_folder(repo)
    repo.commit()
    repo.remove("research/notes.md")
    repo.commit()


@refused("COM-7", "private", "The message holds a home network address")
def private_message(repo: Repo) -> None:
    repo.commit("docs(research): add notes\n\nThey are on 10.0" + f".0.5 now.\n\n{TRAILER}\n")


@refused("COM-7", "private", "The message holds a private link")
def session_link_in_a_message(repo: Repo) -> None:
    link = "https://claude" + ".ai/code/session_invented"
    repo.commit(f"docs(research): add notes\n\nThey help.\n\n{TRAILER}\nSee: {link}\n")


@refused("COM-7", "private", "The message holds a private link")
def session_line_in_a_message(repo: Repo) -> None:
    repo.commit(f"docs(research): add notes\n\nThey help.\n\n{TRAILER}\nClaude-Session" + ": invented\n")


@refused("COM-7", "private", "The author line")
def private_author(repo: Repo) -> None:
    repo.author = "someone" + "@mail.test"
    repo.commit()


def _invented_token() -> str:
    """Make something that looks like a GitHub token, so that none stands in this file."""
    return "ghp_" + os.urandom(18).hex()


@refused("COM-7", "secrets", "This is a secret (github-pat)")
def token_in_a_file(repo: Repo) -> None:
    repo.write("research/notes.md", f"token: {_invented_token()}\n")


@refused("COM-7", "secrets", "This commit adds a secret")
def token_that_a_later_commit_removed(repo: Repo) -> None:
    token_in_a_file(repo)
    repo.commit()
    repo.remove("research/notes.md")
    repo.commit()


@refused("COM-7", "secrets", "The message holds a secret")
def token_in_a_message(repo: Repo) -> None:
    repo.commit(f"docs(research): add notes\n\nUse {_invented_token()} for it.\n\n{TRAILER}\n")


@refused("LAY-7", "dependencies", "Correct tools/scenarios/pyproject.toml")
def undeclared_import(repo: Repo) -> None:
    repo.change("tools/scenarios/src/scenarios/reader.py", '"""\n\n\ndef', '"""\n\nimport pytest\n\n\ndef')


@refused("LAY-7", "dependencies", "not used")
def unused_dependency(repo: Repo) -> None:
    text = PACKAGE.format(name="scenarios").replace("[]", '["pytest"]')
    repo.write("tools/scenarios/pyproject.toml", text)


@refused("LAY-7", "dependencies", "in no package")
def python_outside_a_package(repo: Repo) -> None:
    repo.write("research/analysis.py", "print(1)\n")
