"""Invented research records, made from the forms in standards/templates/."""

import json
import re

from repo import ROOT, TRAILER, Repo

EXPERIMENT = "research/experiments/EXP-20260102-01-walls"
FINDING = "research/findings/F-0001-walls.md"
README = "research/findings/README.md"
PLAN, RESULTS, MATCHES = (f"{EXPERIMENT}/{name}" for name in ("plan.md", "results.md", "matches-20260103.jsonl"))
SCHEMA = "standards/templates/match.schema.json"
SECOND = "research/experiments/EXP-20260102-02-gates"
MESSAGE = f"research(walls): record it\n\nWe want to know.\n\n{TRAILER}\n"


def fill(form: str, title: str, **lines: str) -> str:
    """Fill in a form from standards/templates/. What is not named gets some text."""
    text = (ROOT / f"standards/templates/{form}.md").read_text(encoding="utf-8")
    text = re.sub(r"^# .*", f"# {title}", text)
    for name, value in lines.items():
        text, found = re.subn(
            rf"^- {name.replace('_', ' ')}: .*", f"- {name.replace('_', ' ')}: {value}", text, flags=re.M
        )
        assert found == 1, name
    return re.sub(r"\.\.\. ", "Here is ", text)


def plan(number: str = "01", review: str = "Someone. The stop is clearer.") -> str:
    """Return a complete plan."""
    title = f"EXP-20260102-{number}: Do walls stop an army?"
    return fill("experiment-plan", title, Found="nothing", Attempt="1", Stop="after 40 games", Review=review)


def finding(number: str = "0001") -> str:
    """Return a finding after its review."""
    text = fill(
        "finding", f"F-{number}: Walls stop an army", Status="current", Confidence="moderate", Game="aoe2-de 1.2"
    )
    return text.replace("## Evidence\n", "## Evidence\n\n[Results](https://example.org/walls).\n")


def match(commit: str, **changes: object) -> str:
    """Return the line of one match."""
    line: dict[str, object] = {
        "plan": commit,
        "game": "aoe2-de",
        "build": "1.2",
        "players": [{"name": "ours", "version": commit}, {"name": "theirs", "version": "3"}],
        "map": {"name": "Arena", "sha256": None},
        "settings": {"speed": "fast", "population": 200},
        "seed": None,
        "result": 1,
        "seconds": 1800,
        "files": {"0001.aoe2record": "0" * 64},
    }
    return json.dumps(line | changes) + "\n"


def add_records(repo: Repo) -> None:
    """Commit a plan, and then its match, its results and its finding."""
    repo.write(SCHEMA, (ROOT / SCHEMA).read_text(encoding="utf-8"))
    repo.write(PLAN, plan())
    repo.commit(MESSAGE)
    commit = repo.git("rev-parse", "HEAD")
    repo.write(MATCHES, match(commit))
    link = "[F-0001](../../findings/F-0001-walls.md)"
    title = "EXP-20260102-01: They do"
    repo.write(
        RESULTS,
        fill("experiment-results", title, Status="accepted", Outcome="pass", Plan=commit, Findings=link),
    )
    repo.write(FINDING, finding())
    repo.write(README, "# Findings\n\nCurrent build: 1.2\n")
    repo.commit(MESSAGE)
