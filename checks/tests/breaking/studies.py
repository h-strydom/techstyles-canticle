"""Examples for the records in research/."""

from breaking.example import refused
from checks.records import values
from invented import EXPERIMENT, FINDING, MATCHES, PLAN, README, RESULTS, SECOND, finding, match, plan
from repo import Repo


@refused("FND-1", "findings", "used twice")
def finding_with_a_used_number(repo: Repo) -> None:
    repo.write("research/findings/F-0001-gates.md", finding())


@refused("FND-1", "findings", "with a link")
def finding_without_evidence(repo: Repo) -> None:
    repo.write("research/findings/F-0002-gates.md", finding("0002").replace("](https://example.org/walls)", "]"))


@refused("FND-2", "findings", "never rewritten or removed")
def rewritten_claim(repo: Repo) -> None:
    repo.change(FINDING, "Walls stop", "Walls never stop")
    repo.commit()


@refused("FND-2", "findings", "never rewritten or removed")
def removed_finding(repo: Repo) -> None:
    repo.remove(FINDING)


@refused("FND-2", "findings", "no other finding F-0009")
def finding_replaced_by_nothing(repo: Repo) -> None:
    repo.change(FINDING, "Status: current", "Status: refuted by F-0009")


@refused("FND-3", "findings", "aoe2-de or return-of-rome and the build")
def finding_without_a_build(repo: Repo) -> None:
    repo.change(FINDING, "aoe2-de 1.2", "aoe2-de")


@refused("FND-3", "findings", "Current build")
def current_build_is_not_known(repo: Repo) -> None:
    repo.change(README, "1.2", "not known")


@refused("FND-4", "findings", "high, moderate, low or very-low")
def finding_with_another_word(repo: Repo) -> None:
    repo.change(FINDING, "moderate", "certain")


@refused("FND-5", "experiments", "also when it did not work")
def results_without_a_finding(repo: Repo) -> None:
    repo.change(RESULTS, "[F-0001](../../findings/F-0001-walls.md)", "none")


@refused("RES-2", "experiments", "`- Found: ...`", also=("RES-1",))
def plan_that_does_not_say_what_was_found(repo: Repo) -> None:
    repo.write(f"{SECOND}/plan.md", plan("02").replace("- Found: nothing\n", ""))


def _play(repo: Repo, text: str, day: str = "20260104") -> None:
    """Commit a second plan, and write a match for it."""
    repo.write(f"{SECOND}/plan.md", text)
    repo.commit()
    files = {"0002.aoe2record": "2" * 64}
    repo.write(f"{SECOND}/matches-{day}.jsonl", match(repo.git("rev-parse", "HEAD"), files=files))


@refused("RES-3", "experiments", "nobody had reviewed")
def match_before_the_review(repo: Repo) -> None:
    _play(repo, plan("02", "Not yet, waiting for someone"))


@refused("RES-3", "experiments", "nobody had reviewed")
def match_with_no_as_the_review(repo: Repo) -> None:
    _play(repo, plan("02", "no"))


@refused("RUN-1", "experiments", "An experiment stays")
def removed_experiment(repo: Repo) -> None:
    for path in (PLAN, RESULTS, MATCHES):
        repo.remove(path)
    repo.commit()


@refused("RUN-1", "experiments", "accepted ones never changed")
def rewritten_results(repo: Repo) -> None:
    repo.change(RESULTS, "Outcome: pass", "Outcome: fail")
    repo.commit()


@refused("RUN-2", "experiments", "Without a plan nothing counts")
def match_without_a_committed_plan(repo: Repo) -> None:
    repo.write(f"{SECOND}/plan.md", plan("02"))
    repo.write(f"{SECOND}/matches-20260104.jsonl", match(repo.git("rev-parse", "HEAD")))


@refused("RUN-3", "experiments", "The plan changed after the start")
def pass_mark_moved_after_the_start(repo: Repo) -> None:
    repo.change(PLAN, "after 40 games", "after 10 games")
    repo.commit()


@refused("RUN-3", "experiments", "`- Pass: ...`")
def plan_without_a_pass_mark(repo: Repo) -> None:
    repo.write(f"{SECOND}/plan.md", plan("02").replace("- Pass: Here", "- Pass: ... here"))


@refused("RUN-4", "experiments", "data.build")
def match_without_a_build(repo: Repo) -> None:
    repo.write(MATCHES, match("0" * 40, build=""))


@refused("RUN-4", "experiments", "Only add lines")
def changed_match(repo: Repo) -> None:
    repo.change(MATCHES, '"result": 1', '"result": 2')
    repo.commit()


@refused("RUN-8", "experiments", "data.files")
def match_without_a_recording(repo: Repo) -> None:
    repo.write(MATCHES, match("0" * 40, files={}))


@refused("RUN-8", "languages", "stay outside git")
def recording_in_git(repo: Repo) -> None:
    repo.write(f"{EXPERIMENT}/0001.aoe2record", "\0")


@refused("FND-1", "findings", "starts with ...")
def finding_with_an_empty_part(repo: Repo) -> None:
    repo.write("research/findings/F-0002-gates.md", finding("0002").replace("## Limits\n\n", "## Limits\n\n... "))


@refused("RUN-3", "experiments", "starts with ...")
def plan_without_a_question(repo: Repo) -> None:
    repo.write(f"{SECOND}/plan.md", plan("02").replace("Do walls", "... do walls"))


@refused("RUN-3", "experiments", "Deviations` as the last part")
def part_after_the_deviations(repo: Repo) -> None:
    repo.write(PLAN, (repo.root / PLAN).read_text(encoding="utf-8") + "\n## Pass\n\nAlways.\n")


@refused("RUN-2", "experiments", "later than these matches")
def plan_after_the_matches(repo: Repo) -> None:
    _play(repo, plan("02"), "20251231")


@refused("RUN-4", "experiments", "already belongs to")
def match_counted_on_two_days(repo: Repo) -> None:
    text = (repo.root / MATCHES).read_text(encoding="utf-8")
    repo.write(MATCHES.replace("0103", "0104"), text.replace("1800", "1801"))


@refused("RUN-1", "experiments", "never removed")
def removed_failed_results(repo: Repo) -> None:
    open_results_under_a_reviewed_finding(repo)
    repo.commit()
    repo.remove(f"{SECOND}/results.md")


@refused("FND-5", "experiments", "write `- Status: accepted`")
def open_results_under_a_reviewed_finding(repo: Repo) -> None:
    _play(repo, plan("02"))
    text = (repo.root / RESULTS).read_text(encoding="utf-8").replace("accepted", "proposed").replace("-01:", "-02:")
    commit = values(text)["Plan"]
    repo.write(f"{SECOND}/results.md", text.replace(commit, repo.git("rev-parse", "HEAD")).replace("pass", "fail"))


@refused("RUN-1", "experiments", "to the next free number")
def experiment_with_a_used_number(repo: Repo) -> None:
    repo.write(f"{EXPERIMENT[:-6]}-gates/plan.md", plan())


@refused("RUN-1", "experiments", "An experiment stays")
def plan_moved_and_then_removed(repo: Repo) -> None:
    for folder in (SECOND, SECOND.replace("02-gates", "03-gates")):
        repo.write(f"{folder}/plan.md", plan(folder[-8:-6]).replace("walls", "gates"))
        repo.commit()
        repo.remove(f"{folder}/plan.md")
