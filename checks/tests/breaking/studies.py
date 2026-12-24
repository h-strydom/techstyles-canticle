"""Examples for the records in research/."""

from breaking.example import refused
from invented import EXPERIMENT, FINDING, MATCHES, PLAN, README, RESULTS, finding, match, plan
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
    repo.change(README, "1.2", "unknown")


@refused("FND-4", "findings", "high, moderate, low or very-low")
def finding_with_another_word(repo: Repo) -> None:
    repo.change(FINDING, "moderate", "certain")


@refused("FND-5", "experiments", "also when it did not work")
def results_without_a_finding(repo: Repo) -> None:
    repo.change(RESULTS, "[F-0001](../../findings/F-0001-walls.md)", "none")


@refused("RES-2", "experiments", "`- Found: ...`", also=("RES-1",))
def plan_that_does_not_say_what_was_found(repo: Repo) -> None:
    repo.write(f"{EXPERIMENT[:-8]}02-gates/plan.md", plan("02").replace("- Found: nothing\n", ""))


@refused("RES-3", "experiments", "nobody had reviewed")
def match_before_the_review(repo: Repo) -> None:
    folder = f"{EXPERIMENT[:-8]}02-gates"
    repo.write(f"{folder}/plan.md", plan("02").replace("Review: Someone", "Review: not yet"))
    repo.commit()
    repo.write(f"{folder}/matches-20260104.jsonl", match(repo.git("rev-parse", "HEAD")))


@refused("RES-4", "experiments", "1, or 2 to 5")
def sixth_try(repo: Repo) -> None:
    repo.write(f"{EXPERIMENT[:-8]}02-gates/plan.md", plan("02", "6 of EXP-20260102-01"))


@refused("RES-4", "experiments", "a number that no other try has")
def second_try_twice(repo: Repo) -> None:
    for number in ("02", "03"):
        repo.write(f"{EXPERIMENT[:-8]}{number}-gates/plan.md", plan(number, "2 of EXP-20260102-01"))


@refused("RUN-1", "experiments", "An experiment stays")
def removed_experiment(repo: Repo) -> None:
    for path in (PLAN, RESULTS, MATCHES):
        repo.remove(path)
    repo.commit()


@refused("RUN-1", "experiments", "Accepted results are never changed")
def rewritten_results(repo: Repo) -> None:
    repo.change(RESULTS, "Outcome: pass", "Outcome: fail")
    repo.commit()


@refused("RUN-2", "experiments", "Without a plan nothing counts")
def match_without_a_committed_plan(repo: Repo) -> None:
    repo.write(f"{EXPERIMENT[:-8]}02-gates/plan.md", plan("02"))
    repo.write(f"{EXPERIMENT[:-8]}02-gates/matches-20260104.jsonl", match(repo.git("rev-parse", "HEAD")))


@refused("RUN-3", "experiments", "The plan changed after the start")
def pass_mark_moved_after_the_start(repo: Repo) -> None:
    repo.change(PLAN, "after 40 games", "after 10 games")
    repo.commit()


@refused("RUN-3", "experiments", "`- Pass: ...`")
def plan_without_a_pass_mark(repo: Repo) -> None:
    repo.write(f"{EXPERIMENT[:-8]}02-gates/plan.md", plan("02").replace("- Pass: Here", "- Pass: ... here"))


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
