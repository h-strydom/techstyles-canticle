# Commits, branches and what may be public

```
fix(tools/scenarios): keep trigger order when saving

The game runs triggers in file order. Saving sorted them by name, so
two missions ended at the wrong moment.

Ticket: 4061
```

### COM-1

The first line is `type(scope): summary`, written as an instruction. The scope is the package or folder. The types are `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `chore`, `revert`, and `research` for plans, results and findings.

- Source: [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/). The type `research` is ours.
- Mark: common practice
- Check: in place (`commits`) for the form. A reviewer judges the scope and the wording.

### COM-2

The body says why the change is needed. It names the ticket as `Ticket: 4061`, never with `#`, because GitHub would link that to an unrelated issue. Merge commits need no body, and GitHub's own merge message is accepted.

- Source: [Git, submitting patches](https://git-scm.com/docs/SubmittingPatches) for the body. The ticket line is ours.
- Mark: common practice
- Check: in place (`commits`) for a body, the ticket and the `#`. A reviewer judges whether the body says why.

### COM-3

One commit holds one change, with its tests. Above about 400 changed lines, consider a split. Size never blocks a commit.

- Source: [Google, small changes](https://google.github.io/eng-practices/review/developer/small-cls.html). The 400 is ours.
- Mark: common practice
- Check: reviewer

### COM-4

Each task has its own short branch. It enters `main` with a merge commit (`--no-ff`).

- Source: [git merge](https://git-scm.com/docs/git-merge) for the method
- Mark: our own judgement
- Check: reviewer

### COM-5

Commits that someone else may have are never rewritten: no rebase and no forced push. [Decision 0007](decisions/0007-game-art-is-in-the-repository.md) and [decision 0018](decisions/0018-missions-of-aoe1-are-in-the-repository.md) allow the only two exceptions.

- Source: none
- Mark: our own judgement
- Check: reviewer

### COM-6

Agents commit at sensible points. The agent that hands a version over pushes it to GitHub too: only `main`, and only the commit that `exchange` has accepted.

- Source: none. See decisions [0002](decisions/0002-agents-commit-owner-pushes.md), [0042](decisions/0042-agents-push-checked-versions.md) and [0008](decisions/0008-owners-copy-is-on-the-pc.md).
- Mark: our own judgement
- Check: reviewer. `exchange` runs all checks before it accepts a commit.

### COM-7

This repository is public. Keep out personal names, email addresses, home network addresses, private paths, private links and secrets. A link to an agent session is a private link. This covers file names, branch names, commit messages and the author line too.

- Source: none
- Mark: our own judgement
- Check: in place (`private`) for addresses, home folders, local links and session links, and in place (`secrets`) for keys and passwords. Both read file names, messages and every version of a file. A reviewer looks for names, and for private details inside binary files.
