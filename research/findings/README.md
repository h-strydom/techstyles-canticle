# Findings

What we know, one claim in each file. The rules are in [findings](../../standards/findings.md).

Current build: 26272505

That is the Steam build of Age of Empires II: Definitive Edition, installed on 2026-12-24. Return of Rome is part of the same program.

## Search

Search all of `research/`, because a plan holds the words of the question:

```
git grep -i -n -e "network drive" -e "NAS" -- research
```

Try two or three other words for the same thing before you say that nothing is known. Then read the `Status` line of the finding. To see every claim: `git grep -h "^# F-" -- research/findings`.

## After a game update

1. Write the new build in the line `Current build` above.
2. `uv run check --recheck` lists the findings that were not tested on it. This never makes a check fail.
3. When you need such a finding, test it again. If it still holds, add a line under its `Rechecks`. If not, write a new finding that supersedes it.
