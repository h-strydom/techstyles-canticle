# Instructions for agents

The rules are in [standards/](standards/README.md). This file lists only what you would otherwise miss.

## State of the repository

- Run `uv run check --setup` once in a new copy. It sets up the hooks for commits and pushes.
- The checks cover Python, TypeScript and CSS, commits, folders, these documents and the research records. The tools are listed in [tools/](tools/README.md). The first project, `projects/ror-missions`, reads the original missions and builds them as mods; which campaigns are finished stands in its README.
- Each rule says in its Check line what guards it. Where that is a reviewer, check the rule yourself, and do not report it as checked.
- Only known kinds of files are accepted. Rust and JavaScript are refused until their [first package brings the checks](checks/README.md#open-a-language).
- Do not create packages, folders or settings for later use ([LAY-5](standards/layout.md#lay-5)).

## Ticket numbers

A number such as #4062 is a ticket in the owner's private tracker. It is not a GitHub issue, and you may not be able to open it. In commit messages write `Ticket: 4062` ([COM-2](standards/commits.md#com-2)).

## Never

- Push to GitHub, or change a remote ([COM-6](standards/commits.md#com-6)).
- Rebase or force ([COM-5](standards/commits.md#com-5)).
- Write private details. The repository is public ([COM-7](standards/commits.md#com-7)). Say "the owner".
- Open the files of another AI for the game, or ask how one works ([OPP-2](standards/opponents.md#opp-2)). This includes the game's own AI, in the game folder and on the web.
- Put art of the games anywhere but in `borrowed/game-art/` ([BOR-5](standards/borrowed.md#bor-5)).
- Edit a file in `borrowed/` ([BOR-3](standards/borrowed.md#bor-3)).
- Rewrite a finding, an accepted decision or a plan that has started ([FND-2](standards/findings.md#fnd-2), [DEC-3](standards/decisions.md#dec-3), [RUN-3](standards/experiments.md#run-3)).

## Before you start

| Work | Read |
|---|---|
| Any code | [layout](standards/layout.md), [sharing](standards/sharing.md), [size](standards/size.md), [tests](standards/tests.md), and the file for the language |
| TypeScript or an interface | [react](standards/react.md), [the shared parts](tools/interface/README.md), [add a package](checks/README.md#add-a-typescript-package) |
| A question or experiment | [research](standards/research.md), [experiments](standards/experiments.md), [findings](standards/findings.md) |
| The computer player | [opponents](standards/opponents.md), [decision 0003](standards/decisions/0003-brain-apart-from-the-game.md) |
| A file from elsewhere | [borrowed](standards/borrowed.md) |
| A review | [review](standards/review.md) |

Search for an existing part before you write a new one, and [search the findings](research/findings/README.md#search) before you investigate. Answer from the finding when there is one.

## Before you commit

- Read [commits](standards/commits.md). Stage files by name.
- Run `uv run check`. The hook before a commit runs only the quick part. The hook before a push runs everything, and a red result stops it.
- A fix has a test that you saw fail first ([TST-1](standards/tests.md#tst-1)).
- A change that a player of the missions notices has a line in [the changelog](projects/ror-missions/CHANGELOG.md), under Unreleased, in the form on top of the file: one sentence, what happens now. Good: "Claiming Territory: the Pelasgians build a Dock." Bad: "The Pelasgians can now build a Dock, where before they could not, which you asked for." `git take` shows it to the owner. When the owner reports a fault in a version, look first whether a later version or a branch in work has the fix.
- A decision that needs a record has one ([DEC-1](standards/decisions.md#dec-1)).

## Handing over work

Remotes: `exchange` takes a version first, after all checks. `origin` is GitHub, and public: it gets the same commit afterwards ([COM-6](standards/commits.md#com-6)). It can hold commits of the owner.

1. `git fetch exchange` and `git fetch origin`. Merge `exchange/main`, and `origin/main` when it exists, into your branch.
2. `uv run check` gives 0 problems, and the review that [REV-1](standards/review.md#rev-1) asks for is done.
3. When Unreleased in the changelog has lines: `uv run ror-missions release`, and commit that file alone. It is the last commit before the merge, because the number counts it and the merge.
4. Merge into `main` with `--no-ff`, then `git push exchange main`. If the push is refused, start again at step 1. A test fails on a number that no longer fits; then take the new heading out and release again.
5. When `exchange/main` is your commit: `git push --no-verify origin main`. All checks ran on it in step 4.

The owner takes it with `git take`, which only moves forward and then installs the finished campaigns ([decision 0020](standards/decisions/0020-git-take-installs.md)). It refuses when the owner has commits that you have not merged. Then the owner pushes first, you start again at step 1, and the owner takes it.

## When a rule is wrong

Do not work around it. Tell the owner what it blocks and what you suggest. A few rules allow an exception, in the form of [CHK-4](standards/checks.md#chk-4).
