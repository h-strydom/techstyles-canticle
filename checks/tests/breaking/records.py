"""Examples for commits, rules, decisions and AGENTS.md."""

from breaking.example import refused
from repo import DECISION, TRAILER, Repo

RULES = "standards/size.md"
RECORD = "standards/decisions/0001-one-repository.md"
AGENTS = "AGENTS.md"


@refused("COM-1", "commits", "The first line must look like")
def message_without_type(repo: Repo) -> None:
    repo.commit(f"Added some notes\n\nThey help.\n\n{TRAILER}\n")


@refused("COM-1", "commits", "second line empty")
def message_without_empty_line(repo: Repo) -> None:
    repo.commit(f"docs(research): add notes\nThey help.\n\n{TRAILER}\n")


@refused("COM-2", "commits", "why the change is needed")
def message_without_reason(repo: Repo) -> None:
    repo.commit(f"docs(research): add notes\n\n{TRAILER}\nSigned-Off-By: Someone\n")


@refused("COM-2", "commits", "Name the ticket")
def message_without_ticket(repo: Repo) -> None:
    repo.commit("docs(research): add notes\n\nThey help.\n")


@refused("COM-2", "commits", "Leave out the #")
def message_with_github_link(repo: Repo) -> None:
    repo.commit(f"docs(research): add notes\n\nThey help with #12.\n\n{TRAILER}\n")


@refused("TST-1", "commits", "failed before it")
def fix_without_test(repo: Repo) -> None:
    repo.write("tools/scenarios/src/scenarios/reader.py", "")
    repo.commit(f"fix(tools/scenarios): read empty lines\n\nThey stopped it.\n\n{TRAILER}\n")


@refused("DEC-2", "decisions", "NNNN-title.md")
def record_with_a_wrong_name(repo: Repo) -> None:
    repo.write("standards/decisions/Second.md", DECISION)


@refused("DEC-2", "decisions", "## Consequences")
def record_without_consequences(repo: Repo) -> None:
    text = DECISION.replace("0001", "0002").replace("## Consequences", "## Later")
    repo.write("standards/decisions/0002-later.md", text)


@refused("DEC-2", "decisions", "used twice")
def record_with_a_used_number(repo: Repo) -> None:
    repo.write("standards/decisions/0001-again.md", DECISION)


@refused("DEC-2", "decisions", "no other record 0009")
def record_superseded_by_nothing(repo: Repo) -> None:
    repo.change(RECORD, "accepted", "superseded by 0009")


@refused("DEC-2", "decisions", "Two pages")
def long_record(repo: Repo) -> None:
    repo.write("standards/decisions/0002-long.md", DECISION.replace("0001", "0002") + "word " * 1000)


@refused("DEC-3", "decisions", "never rewritten")
def rewritten_record(repo: Repo) -> None:
    repo.change(RECORD, "We use one.", "We use two.")


@refused("DEC-3", "decisions", "never rewritten")
def committed_rewrite_of_a_record(repo: Repo) -> None:
    rewritten_record(repo)
    repo.commit()


@refused("DEC-3", "decisions", "never rewritten or removed")
def removed_record(repo: Repo) -> None:
    repo.remove(RECORD)
    repo.commit()


@refused("DEC-3", "decisions", "never rewritten")
def record_rewritten_in_a_merge(repo: Repo) -> None:
    """The merge changes a record that only the other branch has, so its first parent shows a new file."""
    path = "standards/decisions/0002-two.md"
    _ = repo.git("switch", "--quiet", "--create", "work")
    repo.write(path, DECISION.replace("0001", "0002"))
    repo.commit()
    _ = repo.git("switch", "--quiet", "main")
    _ = repo.git("merge", "--quiet", "--no-ff", "--no-commit", "work")
    repo.change(path, "We use one.", "We use two.")
    repo.commit("Merge branch 'work'")


@refused("WRI-2", "rules", "used twice")
def rule_id_used_twice(repo: Repo) -> None:
    repo.change(RULES, "### SIZ-9", "### SIZ-1")


@refused("WRI-2", "links", "leads to nothing")
def broken_link(repo: Repo) -> None:
    repo.write("research/notes.md", "Read [this](missing.md).\n")


@refused("WRI-2", "links", "also in capitals")
def link_with_other_capitals(repo: Repo) -> None:
    repo.write("research/notes.md", "Read [this](../standards/readme.md).\n")


@refused("WRI-2", "links", "no heading for #siz-7")
def broken_anchor(repo: Repo) -> None:
    repo.write("research/notes.md", "Read [this](../standards/size.md#siz-7).\n")


@refused("WRI-3", "rules", "`magic` does not exist")
def check_that_does_not_exist(repo: Repo) -> None:
    repo.change(RULES, "Check: reviewer", "Check: in place (`magic`)")


@refused("WRI-3", "rules", "`copies` guards other rules")
def check_that_guards_another_rule(repo: Repo) -> None:
    repo.change(RULES, "Check: reviewer", "Check: in place (`copies`)")


@refused("WRI-4", "agents-file", "must stay under 200")
def long_agents_file(repo: Repo) -> None:
    repo.write(AGENTS, "word\n" * 200)
