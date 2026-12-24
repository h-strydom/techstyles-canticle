# 0006: The programs behind the checks

Status: proposed
Date: 2026-12-24

## Context

A known program is better than a script of our own, if it does the same work. It must run on Windows and Linux, come through uv with a fixed version, and need nothing else.

## Decision

These come from PyPI, and `uv.lock` fixes their versions and hashes:

| Program | For |
|---|---|
| [ruff](https://docs.astral.sh/ruff/) | Format, common errors, size and complexity of functions |
| [basedpyright](https://docs.basedpyright.com/) | Types. It brings its own Node, which is not installed on the computer |
| [deptry](https://deptry.com/) | Declared dependencies |
| [jscpd](https://github.com/kucherenko/jscpd) | Copies. Since version 5 it is one program without Node |
| [betterleaks](https://github.com/betterleaks/betterleaks) | Secrets, in files, in every old version and in messages. Its online validation is off |
| [pytest](https://docs.pytest.org/), [coverage](https://coverage.readthedocs.io/), [diff-cover](https://github.com/Bachmann1234/diff-cover) | Tests, and which changed lines they run |

We write our own check where no program fits:

- **Imports between folders.** [import-linter](https://import-linter.readthedocs.io/) needs a list of packages, and there are none yet. It also skips tests and loose scripts. Ours is one file.
- **File size, kinds of files, folders, commits, borrowed files, rules, links and decisions.** These follow our own forms.
- **Private details.** Programs for secrets do not look for addresses and home folders. Our patterns are general, and hold no real value of the owner.

[Gitleaks](https://github.com/gitleaks/gitleaks) and [detect-secrets](https://github.com/Yelp/detect-secrets) were the other choices for secrets. The first has no package on PyPI. The second had its last release in 2024.

## Consequences

- An upgrade is a commit that changes `uv.lock`, and the examples show whether each rule still works.
- Betterleaks is less than a year old. If it stops, only one file of ours uses it.
- These programs read comments and files that switch them off. The checks refuse those, or start the program so that it ignores them.
- A program can be wrong. Then the exception names the rule and the reason ([CHK-4](../checks.md#chk-4)).
