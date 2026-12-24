# Writing

### WRI-1

Write plain, direct English for a reader who is not a native speaker. Use short sentences. No em-dashes and no slogans.

- Source: none
- Mark: our own judgement
- Check: reviewer

### WRI-2

A rule stands in one place. Other files link to its id. An id is never reused, and every link works.

- Source: none
- Mark: our own judgement
- Check: in place (`rules`, `links`) for an id that stands twice, and for links inside the repository. Links to websites are not opened. A reviewer looks for an old id that is used again.

### WRI-3

A rule names its source, its mark and its check. A rule that no check and no reviewer can judge is deleted.

- Source: none
- Mark: our own judgement
- Check: in place (`rules`) for the name of the check: it exists and guards the rule. A reviewer looks at the other parts.

### WRI-4

`AGENTS.md` stays under 200 lines and holds only what an agent cannot find out by itself.

- Source: [Claude Code, memory](https://code.claude.com/docs/en/memory) for the length. [Gloaguen et al.](https://arxiv.org/abs/2602.11988) found that repository overviews do not help agents.
- Mark: common practice
- Check: in place (`agents-file`) for the length. A reviewer looks at the rest.
