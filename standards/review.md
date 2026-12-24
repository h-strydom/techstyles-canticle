# Review

### REV-1

An independent agent reviews every change to `tools/`, `checks/`, `.github/` and the `pyproject.toml` at the root. It gets the change and the task, not the author's reasoning. It comes after the checks and never replaces them.

- Source: [SWE-PRBench](https://arxiv.org/abs/2603.26130): eight models found 15 to 31% of what human reviewers flagged
- Mark: our own judgement
- Check: reviewer. Nothing refuses an unreviewed change yet.

### REV-2

The reviewer searches the repository for code that already does the same thing.

- Source: [Huang et al.](https://arxiv.org/abs/2601.21276): agents often ignore code they could reuse
- Mark: our own judgement
- Check: reviewer

### REV-3

The reviewer goes through the task point by point, then through the rules that apply and that no tool checks yet. Each problem names the file, the line and what goes wrong.

- Source: none
- Mark: our own judgement
- Check: reviewer

### REV-4

Each kind of work has its own proof:

| Work | What proves it |
|---|---|
| Tools | Tests, checks and an independent review |
| AI | It wins, it adapts, and it is hard to exploit |
| Crucible and missions, how they feel | The owner plays and gives feedback |
| Crucible, balance | Match data |

- Source: none
- Mark: our own judgement
- Check: reviewer
