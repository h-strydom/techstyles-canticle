# 0009: Research records are short text, and matches are lines of JSON

Status: accepted
Date: 2026-12-24

## Context

The rules for plans, results, findings and matches need forms that a check can read. People and agents write the first three. A machine writes the matches, about 250 a night, for years.

The first forms had a block of YAML with up to 20 fields, and a JSON Schema for findings. YAML reads some values wrongly: a build becomes a number, and a colon in a claim is an error. Many fields served no rule.

## Decision

- **Plans, results and findings** are Markdown with a few lines such as `- Status: current`. Our rules look the same. Reading them needs no other program. The check holds the form, so there is no schema beside it.
- **A record may be corrected while it is `proposed`**, as a decision may. So a review can change it. A plan has no status: the first match closes it.
- **Matches** are JSON, one line each, one file for each day, beside the plan. [One schema](../templates/match.schema.json) describes the line, so that a match runner in any language can use it. A later field is optional, because old lines stay as they are.
- **[fastjsonschema](https://github.com/horejsek/python-fastjsonschema)** reads that schema. It is a new dependency, needs nothing else, and is fast enough to read every line in each run. The better known jsonschema needs four more packages, one of them compiled.
- **Recordings and raw logs** stay outside git. The line of a match has their hashes, so there is no second list.
- **Search is `git grep`.** It works on every system, for a person and an agent, and cannot be out of date. An index would be one more thing to keep right.
- **The current build**, as Steam numbers it, stands in `research/findings/README.md`. A list of findings to recheck is an option of the command, and never a problem.

Nothing starts matches yet. The first runner brings its own test that it refuses to start without a complete plan, because no code imports from `checks/`.

## Consequences

- We measured one invented year of 250 matches a night: 570 bytes a match and 52 MB of files, which git stores in 9 MB. The full run then takes about 10 seconds longer, most of it in the search for private details. The hook before a commit reads only the match files that are staged. If that becomes too much, older matches need another place, and a new record.
- A match can be run again only with the same build of the game, and the game updates itself.
- Two branches can take the same number. The check sees that after the merge, and its message says the way out: move one to the next number, or, for two experiments with matches, note it under Deviations.
- The date of a plan is the date in its commit, and that can be invented. The check finds mistakes, not a lie.
- `Attempt`, `Searched` and `Review` show what somebody wrote. Whether it is honest is for the reviewer.
