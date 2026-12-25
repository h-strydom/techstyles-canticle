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


@refused("RS-1", "languages", "standards/rust.md", also=("RS-2", "RS-3"))
def rust_without_checks(repo: Repo) -> None:
    repo.write("tools/scenarios/src/lib.rs", "fn main() {}\n")


@refused("UI-1", "languages", "standards/react.md", also=("UI-2", "UI-3", "UI-4", "UI-5"))
def interface_without_checks(repo: Repo) -> None:
    repo.write("projects/crucible/src/App.tsx", "export const App = () => <button>Go</button>;\n")


@refused("PY-1", "languages", "a Python notebook")
def notebook(repo: Repo) -> None:
    repo.write("research/analysis.ipynb", "{}\n")


@refused("CHK-1", "languages", "not in the list")
def program_without_ending(repo: Repo) -> None:
    repo.write("tools/scenarios/start", "#!/bin/sh\necho hello\n")


# No check has an exception for prototypes, so the plain example covers CHK-3 too.
@refused("SIZ-1", "size", "501 lines and the limit is 500", also=("CHK-3",))
def long_file(repo: Repo) -> None:
    repo.write("research/notes.md", LONG)


@refused("SIZ-1", "size", "limit is 800")
def long_test(repo: Repo) -> None:
    repo.write("tools/scenarios/tests/test_long.py", "assert True\n" * 801)


@refused("SIZ-1", "size", "limit is 500", also=("SIZ-4",))
def generated_file_that_is_not_in_the_list(repo: Repo) -> None:
    repo.write("tools/scenarios/names.json", "[\n" + "1,\n" * 500 + "1\n]\n")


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


@refused("PY-5", "dependencies", "in no package")
def python_outside_a_package(repo: Repo) -> None:
    repo.write("research/analysis.py", "print(1)\n")


@refused("CHK-1", "languages", "not in the list")
def unknown_kind_of_file(repo: Repo) -> None:
    repo.write("tools/scenarios/start.sh", "echo hello\n")


@refused("CHK-1", "layout", "git ignores")
def ignored_file_that_is_committed(repo: Repo) -> None:
    repo.write(".gitignore", "build/\n")
    repo.write("tools/scenarios/build/notes.md", "# Notes\n")
    _ = repo.git("add", "--force", "tools/scenarios/build/notes.md")


@refused("BOR-3", "borrowed", "never edited")
def borrowed_file_renamed_with_an_edit(repo: Repo) -> None:
    repo.remove("borrowed/letters/letters.txt")
    repo.write("borrowed/letters/signs.txt", "a b c d\n")
    repo.commit()


@refused("BOR-3", "borrowed", "never edited")
def borrowed_file_deleted_and_added_again(repo: Repo) -> None:
    repo.remove("borrowed/letters/letters.txt")
    repo.commit()
    repo.write("borrowed/letters/letters.txt", "a b c d\n")
    repo.commit()


@refused("BOR-3", "borrowed", "never edited")
def borrowed_folder_deleted_and_added_again(repo: Repo) -> None:
    folder = repo.root / "borrowed/letters"
    kept = {file.name: file.read_text(encoding="utf-8") for file in folder.iterdir()}
    for name in kept:
        repo.remove(f"borrowed/letters/{name}")
    repo.commit()
    for name, text in (kept | {"letters.txt": "a b c d\n"}).items():
        repo.write(f"borrowed/letters/{name}", text)
    repo.commit()


@refused("COM-7", "private", "The name of this file holds a home network address")
def private_file_name(repo: Repo) -> None:
    repo.write("research/log-192.168" + ".0.5.md", "# Log\n")


@refused("COM-7", "private", "The branch name holds an email address")
def private_branch_name(repo: Repo) -> None:
    _ = repo.git("switch", "--quiet", "--create", "for-someone" + "@mail.test")


@refused("COM-7", "private", "This commit adds a private path")
def private_path_in_an_old_utf16_file(repo: Repo) -> None:
    file = repo.root / "research/notes.md"
    file.parent.mkdir(exist_ok=True)
    _ = file.write_text("It is in /home" + "/someone/games.\n", encoding="utf-16")
    repo.commit()
    repo.remove("research/notes.md")
    repo.commit()


@refused("COM-7", "private", "This commit adds a private path")
def private_path_in_an_old_line_with_plus_signs(repo: Repo) -> None:
    repo.write("research/notes.md", "++ /home" + "/someone/games\n")
    repo.commit()
    repo.remove("research/notes.md")
    repo.commit()


def _only_in_a_merge(repo: Repo, text: str) -> None:
    """Add a file in the merge commit itself, and remove it in the next commit."""
    _ = repo.git("switch", "--quiet", "--create", "work")
    repo.commit()
    _ = repo.git("switch", "--quiet", "main")
    _ = repo.git("merge", "--quiet", "--no-ff", "--no-commit", "work")
    repo.write("research/notes.md", text)
    repo.commit("Merge branch 'work'")
    repo.remove("research/notes.md")
    repo.commit()


@refused("COM-7", "private", "This commit adds a private path")
def private_path_in_a_merge(repo: Repo) -> None:
    _only_in_a_merge(repo, "It is in /home" + "/someone/games.\n")


@refused("COM-7", "secrets", "This commit adds a secret")
def token_in_a_merge(repo: Repo) -> None:
    _only_in_a_merge(repo, f"token: {_invented_token()}\n")


@refused("COM-7", "secrets", "This is a secret")
def token_with_an_exception(repo: Repo) -> None:
    repo.write("research/notes.md", f"token: {_invented_token()} <!-- check: allow COM-7: only an example -->\n")


@refused("COM-7", "secrets", "This commit adds a secret")
def committed_token_with_an_exception(repo: Repo) -> None:
    token_with_an_exception(repo)
    repo.commit()
    repo.remove("research/notes.md")
    repo.commit()


@refused("COM-7", "private", "a private link")
def private_link_with_an_exception(repo: Repo) -> None:
    link = "http://" + "tracker.lan/7"
    repo.write("research/notes.md", f"See {link} <!-- check: allow COM-7/details: only an example -->\n")


@refused("PY-5", "dependencies", "src/ or tests/")
def python_outside_src(repo: Repo) -> None:
    repo.write("tools/scenarios/run.py", '"""Start."""\n')


@refused("BOR-5", "languages", "borrowed/game-art/")
def picture_beside_our_code(repo: Repo) -> None:
    repo.write("projects/crucible/knight.png", "\0")


@refused("BOR-5", "borrowed", "Only pictures")
def sound_in_the_game_art(repo: Repo) -> None:
    repo.write("borrowed/game-art/LICENSE", "The notice.\n")
    repo.write("borrowed/game-art/ORIGIN.md", "Source: the game\nVersion: 1\nDate: 2026-01-02\n")
    repo.write("borrowed/game-art/knight.png", "\0")
    repo.write("borrowed/game-art/horn.wav", "\0")


def _mission_files(repo: Repo) -> None:
    repo.write("borrowed/aoe1-de/LICENSE.md", "The notice.\n")
    repo.write("borrowed/aoe1-de/ORIGIN.md", "Source: the game\nVersion: 1\nDate: 2026-01-02\n")


@refused("BOR-7", "borrowed", "leaves the AI out")
def scenario_beside_the_missions(repo: Repo) -> None:
    _mission_files(repo)
    repo.write("borrowed/aoe1-de/missions/raid-1.aoescn", "x\n")


@refused("BOR-7", "borrowed", "Not allowed: script")
def mission_with_a_word_of_its_own(repo: Repo) -> None:
    _mission_files(repo)
    repo.write("borrowed/aoe1-de/missions/raid-1.json", '{"title": "A Raid", "players": [{"script": "x"}]}\n')


@refused("BOR-7", "borrowed", "This is an AI script. None may enter.")
def mission_with_a_script_for_a_name(repo: Repo) -> None:
    _mission_files(repo)
    script = "(defrule (true) => (attack-now))" * 4
    repo.write("borrowed/aoe1-de/missions/raid-1.json", '{"players": [{"name": "' + script + '"}]}\n')


@refused("BOR-7", "borrowed", "terrain that do not fit the map")
def mission_with_a_script_for_a_map(repo: Repo) -> None:
    _mission_files(repo)
    script = b"(defrule (true) => (attack-now))".hex()
    repo.write("borrowed/aoe1-de/missions/raid-1.json", '{"width": 2, "height": 1, "terrain": ["' + script + '"]}\n')


@refused("BOR-7", "borrowed", "no mission in our form")
def mission_that_is_something_else(repo: Repo) -> None:
    _mission_files(repo)
    repo.write("borrowed/aoe1-de/missions/raid-1.json", "[1]\n")


@refused("BOR-7", "borrowed", "This is no .mp3 file")
def script_named_like_a_voice(repo: Repo) -> None:
    _mission_files(repo)
    repo.write("borrowed/aoe1-de/voices/70010.mp3", "(defrule (true) => (attack-now))\n")


@refused("BOR-7", "borrowed", "This is an AI script")
def script_among_the_texts(repo: Repo) -> None:
    _mission_files(repo)
    repo.write("borrowed/aoe1-de/texts.json", '{"1": "( DefRule (true) => (attack-now))"}\n')


@refused("CHK-4", "languages", "settings for the type checker")
def settings_file_for_the_type_checker(repo: Repo) -> None:
    repo.write("pyrightconfig.json", "{}\n")
