# Canticle

One home for our Age of Empires work: shared tools, projects, and research on a computer player.

It covers two games, Age of Empires II: Definitive Edition and its Return of Rome expansion.

**Status:** the rules are written, and one command checks them. The first tool reads and compares scenario files. There are no projects yet.

## Layout

| Folder | What is in it |
|---|---|
| [tools/](tools/) | Parts that more than one project can use |
| [ai/](ai/) | The computer player |
| [projects/](projects/) | Missions, Crucible and other things to play |
| [research/](research/) | Questions, experiments, findings and the thesis |
| [standards/](standards/) | The rules, the forms to copy and the decisions |
| [checks/](checks/) | The command that checks the rules, and the commit hooks |
| [borrowed/](borrowed/) | Files from other people, with their licence |

## The research question

Can a computer player that sees only what a player can see stay competent in situations it was never prepared for? How much of its strength does it lose, on what, and why? The [literature](research/literature/README.md) shows what is known, and [the sharper question](research/literature/question.md) how we test it.

## How work flows

1. A project needs something, or a question comes up.
2. An agent does the work on its own branch and commits it with tests. For research, it first writes a plan.
3. The checks run. Another agent reviews changes to the tools.
4. Finished work goes to the owner's copy when the owner takes it.
5. The owner plays or runs it, and pushes to GitHub.

## Check your work

You need git and [uv](https://docs.astral.sh/uv/). Restart VS Code after you install uv, or it does not find it. Run this once in each copy, and then the second line whenever you want to know whether everything is in order:

```
uv run check --setup
uv run check
```

## Where to start

- The rules: [standards/README.md](standards/README.md)
- Why it is built this way: [standards/decisions/](standards/decisions/)
- For agents: [AGENTS.md](AGENTS.md)

## Licence

Our own work is under the [MIT licence](LICENSE). It does not cover art of the games or other files in `borrowed/`, which keep their own terms.

**One folder is different:** everything in [tools/scenarios/](tools/scenarios/) is under the [GPL-3.0](tools/scenarios/LICENSE), because it uses AoE2ScenarioParser. [Decision 0011](standards/decisions/0011-the-scenario-parser-is-gpl.md) says what that means for the rest.

This is a private hobby and research project. It has no connection with Microsoft or the makers of the games.
