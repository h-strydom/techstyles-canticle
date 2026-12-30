"""A made-up repository for tests of what git says."""

import subprocess
from pathlib import Path


def git(root: Path, *words: str) -> str:
    who = ("-c", "user.name=a", "-c", "user.email=a@example.com", "-c", "core.hooksPath=none")
    return subprocess.run(["git", *who, *words], cwd=root, capture_output=True, check=True, text=True).stdout.strip()


def commit(root: Path, files: dict[str, str]) -> str:
    for name, text in files.items():
        file = root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        _ = file.write_text(text, encoding="utf-8")
        _ = git(root, "add", name)
    _ = git(root, "commit", "--quiet", "--allow-empty", "-m", "a change")
    return git(root, "rev-parse", "HEAD")
