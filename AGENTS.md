# Instructions for agents

The rules are in [standards/](standards/README.md). This file lists only what you would otherwise miss.

## State of the repository

- No check command, hooks or packages exist yet. #4062 adds them, and #4065 adds the checks on research records.
- Until then you check the rules yourself. Do not report that a check passed when it does not exist.
- Do not create packages, folders or settings for later use ([LAY-5](standards/layout.md#lay-5)).

## Ticket numbers

A number such as #4062 is a ticket in the owner's private tracker. It is not a GitHub issue, and you may not be able to open it. In commit messages write `Ticket: 4062` ([COM-2](standards/commits.md#com-2)).

## Never

- Push, or change a remote ([COM-6](standards/commits.md#com-6)).
- Rebase or force ([COM-5](standards/commits.md#com-5)).
- Write private details. The repository is public ([COM-7](standards/commits.md#com-7)). Say "the owner".
- Open the files of another AI for the game, or ask how one works ([OPP-2](standards/opponents.md#opp-2)). This includes the game's own AI, in the game folder and on the web.
- Edit a file in `borrowed/` ([BOR-3](standards/borrowed.md#bor-3)).
- Rewrite a finding, an accepted decision or a plan that has started ([FND-2](standards/findings.md#fnd-2), [DEC-3](standards/decisions.md#dec-3), [RUN-3](standards/experiments.md#run-3)).

## Before you start

| Work | Read |
|---|---|
| Any code | [layout](standards/layout.md), [sharing](standards/sharing.md), [size](standards/size.md), [tests](standards/tests.md), and the file for the language |
| An interface | [react](standards/react.md) |
| A question or experiment | [research](standards/research.md), [experiments](standards/experiments.md), [findings](standards/findings.md) |
| The computer player | [opponents](standards/opponents.md), [decision 0003](standards/decisions/0003-brain-apart-from-the-game.md) |
| A file from elsewhere | [borrowed](standards/borrowed.md) |
| A review | [review](standards/review.md) |

Search for an existing part before you write a new one, and search the findings before you investigate.

## Before you commit

- Read [commits](standards/commits.md). Stage files by name.
- A fix has a test that you saw fail first ([TST-1](standards/tests.md#tst-1)).
- A decision that needs a record has one ([DEC-1](standards/decisions.md#dec-1)).

## When a rule is wrong

Do not work around it. Tell the owner what it blocks and what you suggest. If you must break it once, follow [CHK-4](standards/checks.md#chk-4).
