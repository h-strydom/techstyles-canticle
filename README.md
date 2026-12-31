# Canticle

One home for our Age of Empires work: shared tools, projects, and research on a computer player.

It covers two games, Age of Empires II: Definitive Edition and its Return of Rome expansion.

**Status:** the first campaigns are on the official mod site, the [AoE1 missions](projects/ror-missions/README.md) grow by version, and the [Crucible](projects/crucible/README.md) can be tried. The rules are written, and one command checks them.

## Layout

| Folder | What is in it |
|---|---|
| [cli/](cli/) | `uv run canticle`, one way into the parts |
| [tools/](tools/) | Parts that more than one project can use |
| [ai/](ai/) | The computer player |
| [projects/](projects/) | Missions, Crucible and other things to play |
| [research/](research/) | Questions, experiments, findings and the thesis |
| [standards/](standards/) | The rules, the forms to copy and the decisions |
| [checks/](checks/) | The command that checks the rules, and the commit hooks |
| [borrowed/](borrowed/) | Files from other people, with their licence |

## Use it

With [uv](https://docs.astral.sh/uv/), in the top folder:

```
uv run --package canticle canticle
```

The longer form installs only what playing needs, about 50 MB; `uv run canticle` brings all that development needs, about 500 MB.

It shows what is installed, and leads through installing, removing and clearing. On Windows you can double-click [canticle.cmd](canticle.cmd). More: [cli/](cli/README.md).

The Crucible starts with a double-click on [crucible.cmd](crucible.cmd), or `uv run crucible`.

## The research question

Can a computer player that sees only what a player can see stay competent in situations it was never prepared for? How much of its strength does it lose, on what, and why? The [literature](research/literature/README.md) shows what is known, and [the sharper question](research/literature/question.md) how we test it.

## How work flows

1. A project needs something, or a question comes up.
2. An agent does the work on its own branch and commits it with tests. For research, it first writes a plan.
3. The checks run. Another agent reviews changes to the tools.
4. Finished work goes to the owner's copy when the owner takes it.
5. It goes to GitHub, and the owner plays or runs it.

## Check your work

You need git and [uv](https://docs.astral.sh/uv/). uv brings Python and Node.js, so install neither. Restart VS Code after you install uv, or it does not find it. Run this once in each copy, and then the second line whenever you want to know whether everything is in order:

```
uv run check --setup
uv run check
```

## Where to start

- The rules: [standards/README.md](standards/README.md)
- Why it is built this way: [standards/decisions/](standards/decisions/)
- For agents: [AGENTS.md](AGENTS.md)

## Licence

Copyright (C) 2026 the Canticle authors. Our own work is under the [GPL-3.0](LICENSE): you may use, change and share it, and a version that you share stays open under the same licence. It comes without any warranty.

The licence does not cover art of the games or other files in `borrowed/`, which keep their own terms. Why we chose it: [decision 0012](standards/decisions/0012-canticle-is-gpl.md).

This is a private hobby and research project. It has no connection with Microsoft or the makers of the games.
