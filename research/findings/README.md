# Findings

What we know, one claim in each file. The rules are in [findings](../../standards/findings.md).

Current build: 101.103.57257

That is the version of the program `AoE2DE_s.exe` of Age of Empires II: Definitive Edition, without the last `.0`. It was read on 2026-12-25, and Steam calls it build 26272505. Findings and matches use the version of the program ([decision 0010](../../standards/decisions/0010-builds-are-program-versions.md)). Return of Rome is part of the same program.

## Search

Search all of `research/`, because a plan holds the words of the question:

```
git grep -i -n -e "network drive" -e "NAS" -- research
```

Try two or three other words for the same thing before you say that nothing is known. Then read the `Status` line of the finding. To see every claim: `git grep -h "^# F-" -- research/findings`.

## After a game update

1. Write the new version of the program in the line `Current build` above, and the Steam number in the text below it.
2. `uv run check --recheck` lists the findings that were not tested on it. This never makes a check fail.
3. When you need such a finding, test it again. If it still holds, add a line under its `Rechecks`. If not, write a new finding that supersedes it.
